from argparse import ArgumentParser
from math import isclose
import os
from pathlib import Path, PureWindowsPath
from tempfile import TemporaryDirectory
from types import SimpleNamespace

from SelectWriterPhase import ORDER, select
from VerifyWriterDecisionHistory import verify_history

from PrepareWriterReopenInput import (
    EXPECTATION_LIMIT,
    NATIVE_LIMIT,
    RECORD_LIMIT,
    ROOT,
    absolute,
    canonical_json,
    check_directories,
    digest,
    exclusive_rename,
    exists,
    observation,
    phase_inputs,
    read_artifact,
    read_pinned,
    read_record,
    reopen_evidence,
    sync_directory,
    write_artifact,
)
from EncoderRoundTrip.Artifacts import DOCUMENT_LIMIT
from PrepareWriterMeasurementRequest import read_expectations
from VerifyWriterWorkerCustody import verify_workers
from ObserveEncoderRoundTrip import compare_observation, require
from PackEncoderRoundTrip import PHASES, state_row
from EncoderRoundTrip.Solidworks import prepare_generation_input
from convert.adapters.solidworks.Container.Format import KPartFormatId
from convert.adapters.solidworks.Core.Preparation.PlanPartWrite import PlanPartWrite
from interchange.document.Models.DocumentModel import CadDocument


def pinned_path(pin, label):
    require(type(pin) is dict and set(pin) == {"path", "sha256", "bytes"}, f"invalid {label} pin")
    path = Path(pin["path"])
    require(path.is_absolute() and type(pin["bytes"]) is int and pin["bytes"] > 0, f"invalid {label} path or size")
    return path


def read_absolute_pin(pin, limit, label):
    path = pinned_path(pin, label)
    _, actual = read_pinned(path, pin["sha256"], limit, label)
    require(actual == pin, f"{label} pin differs from the current file")


def expected_profile(custody, expectations, expectations_sha256):
    owner = custody["custody"]
    bundle = Path(owner["bundle"])
    candidate = custody["candidate"]
    locator = Path(candidate["native_locator"])
    require(bundle.is_absolute() and locator.is_absolute() and not exists(locator), "invalid bundle or occupied candidate locator")
    require(not expectations.is_relative_to(bundle), "independent expectations must be outside the owner bundle")
    check_directories(bundle / "Neutral.json")
    check_directories(expectations)
    raw, expected, _ = read_expectations(expectations, PureWindowsPath(locator))
    require(
        str(expectations) == owner["expectations_path"]
        and digest(raw) == expectations_sha256 == owner["expectations_sha256"]
        and raw == read_artifact(bundle, owner["preparation"]["expectations"], "Expectations.json", EXPECTATION_LIMIT),
        "independent expectations differ from phase custody",
    )
    for role, key in (("original", "control"), ("edited", "edited_control")):
        control = custody["controls"][role]
        require(
            pinned_path(control, role) == Path(expected[key]["native_locator"])
            and control["sha256"] == expected[key]["sha256"],
            f"{role} control differs from independent expectations",
        )
        read_absolute_pin(control, NATIVE_LIMIT, role + " control")

    pins = owner["preparation"]
    candidate_pin = pins["candidate"]
    require(
        candidate == {
            **candidate_pin, "path": str(bundle / locator.name), "native_locator": str(locator),
            "written_at": candidate["written_at"], "offline_regeneration": "byte_identical",
        }
        and candidate_pin["sha256"] not in {expected[key]["sha256"] for key in ("control", "edited_control")},
        "candidate differs from the prepared source pin",
    )
    read_artifact(bundle, candidate_pin, locator.name, NATIVE_LIMIT)
    neutral = read_artifact(bundle, pins["neutral"], "Neutral.json", DOCUMENT_LIMIT)
    document = CadDocument.from_dict(read_record(neutral))
    require(document.source.format_id != KPartFormatId, "expected an authored neutral profile")
    settings = {"native_locator": str(locator), "written_at": candidate["written_at"]}
    original = PlanPartWrite(prepare_generation_input(document, **settings))
    edited = PlanPartWrite(prepare_generation_input(document, expected["edit"], **settings))
    require(
        not original.IsReversed and (original.SketchName, original.FeatureName) == ("Sketch1", "Boss-Extrude1"),
        "the round-trip comparison requires a forward blind boss with the default sketch and feature names",
    )
    depths = {"initial": expected["initial_depth_mm"], "edited": expected["edit"]["value_mm"]}
    require(
        depths == custody["expected_depths_mm"]
        and isclose(original.DepthValue, depths["initial"] * 0.001, rel_tol=1e-12)
        and isclose(edited.DepthValue, depths["edited"] * 0.001, rel_tol=1e-12),
        "independent depths differ from the authored profile or phase custody",
    )
    points = tuple(tuple(round(coord, 12) for coord in point) for point in original.VerticesValue)
    return points, depths["initial"] * 0.001, depths["edited"] * 0.001


def compare_states(records, points, initial, edited):
    before = records["ControlBefore"]["states"]["Rebuilt"]
    opposite = records["EditControl"]["states"]["Rebuilt"]
    checks = {}
    for role in records:
        checks[role] = {}
        for name, state in records[role]["states"].items():
            is_edited = role in ("EditControl", "CandidateReopen") or name == "Edited"
            reference = opposite if is_edited else before
            try:
                require(
                    state["dimension_driving"] is True
                    and all(type(state[key]) is int for key in ("bodies", "faces", "edges", "vertices", "sketch_relations")),
                    "invalid solid or driving dimension fields",
                )
                checks[role][name] = compare_observation(
                    state, points, edited if is_edited else initial, None if state is reference else reference,
                )
                state_row(name, state, reference)
            except (ValueError, KeyError, TypeError) as error:
                raise ValueError(f"{role}/{name}: {error}") from error

    generated_edit = records["CandidateGenerated"]["states"]["Edited"]
    for name, state in records["CandidateReopen"]["states"].items():
        require(state["tree"] == generated_edit["tree"], "saved edit reopened with a different feature tree")
        checks["CandidateReopen"][name] += compare_observation(state, points, edited, generated_edit)
    return checks


def process_order(records):
    identities = [record["oracle_identity"] for record in records.values()]
    builds = {(item["build"], item["revision"], item["sha256"]) for item in identities}
    require(len(builds) == 1, "owned SOLIDWORKS builds differ between observations")
    build, revision, _ = next(iter(builds))
    require(all(type(item) is str and item for item in (build, revision)), "owned SOLIDWORKS build identity is missing")

    intervals = {
        role: (int(identity["started"].removeprefix("windows:")), records[role]["exit"]["exit_filetime"])
        for role, identity in zip(records, identities, strict=True)
    }
    ordered = sorted(intervals.values())
    require(all(left[1] < right[0] for left, right in zip(ordered, ordered[1:])), "owned process lifetimes overlap")
    before, edit_control, generated, after, reopen = (
        intervals[role] for role in ("ControlBefore", "EditControl", "CandidateGenerated", "ControlAfter", "CandidateReopen")
    )
    require(
        before[1] < edit_control[0] and edit_control[1] < generated[0] and generated[1] < min(after[0], reopen[0]),
        "candidate observations are out of order",
    )
    if "FinalControl" in intervals:
        require(after[1] < reopen[0], "intermediate control must exit before candidate reopen")
        require(reopen[1] < intervals["FinalControl"][0], "final control must follow all five observations")
        return True
    return reopen[1] < after[0]


def validate_sequence(history, root_sha256, final_sha256, phase_path, phase_pin, reopen_input, reopen_input_sha256, pins, worker_custody):
    require(set(pins) == set(ORDER) and set(worker_custody) == set(ORDER), "sequence requires six observations and custody pins")
    args = SimpleNamespace(phase_inputs=str(phase_path.parent), phase_sha256=phase_pin["sha256"],
                           reopen_input=str(reopen_input), reopen_sha256=reopen_input_sha256,
                           record=[(role, pins[role]["path"], pins[role]["sha256"]) for role in ORDER])
    _, actual_phase, actual_pins, actual_custody, requests = select(args, include_evidence=True)
    require(canonical_json((actual_phase, actual_pins, actual_custody)) ==
            canonical_json((phase_pin, pins, worker_custody)), "final sequence evidence differs")
    rows = [{"role": role, "request": requests["ControlAfter" if role == "FinalControl" else role],
             "record": pins[role], "custody": worker_custody[role]} for role in ORDER]
    return verify_history(history, root_sha256, final_sha256, phase_pin, rows, requests)


def prepare_handoff(
    reopen_input, reopen_input_sha256, candidate_reopen, expectations, expectations_sha256,
    output, final_control=None, sequence_path=None, sequence_sha256=None, *,
    sequence_root=None, sequence_root_sha256=None, sequence_predecessors=(),
):
    anchors = (sequence_root, sequence_root_sha256, sequence_path, sequence_sha256)
    history = ()
    if any(anchor is not None for anchor in anchors) or sequence_predecessors:
        require(all(anchors), "sequence history requires independent root and final paths and digests")
        history = (sequence_root, *sequence_predecessors, sequence_path)
    if os.name != "nt":
        raise ValueError("owner handoff requires the Windows paths used by the observer")
    if exists(output):
        raise FileExistsError("owner handoff output already exists")
    check_directories(output)
    raw, reopen_input_pin = read_pinned(
        reopen_input / "ReopenInput.json", reopen_input_sha256, EXPECTATION_LIMIT, "reopen custody",
    )
    handoff = read_record(raw)
    require(
        handoff["schema"] == "kit.sw2026.owner-measurement-reopen-input.v1"
        and handoff["stage"] == "awaiting_fresh_reopen" and handoff["write_verification"] == {"status": "pending"},
        "expected a pending owner reopen handoff",
    )
    pinned_phase = handoff["phase_inputs"]
    phase_path = pinned_path(pinned_phase, "phase custody")
    require(phase_path.name == "PhaseInputs.json", "invalid phase custody filename")
    custody, phase_pin, requests = phase_inputs(phase_path.parent, pinned_phase["sha256"])
    require(phase_pin == pinned_phase, "phase custody differs from its reopen pin")
    bundle = Path(custody["custody"]["bundle"])
    locator = Path(custody["candidate"]["native_locator"])
    require(
        not any(output.is_relative_to(path) for path in (ROOT / "src", reopen_input, phase_path.parent, bundle))
        and not locator.is_relative_to(output),
        "owner handoff output must exclude the source tree, existing inputs and encoded candidate locator",
    )

    prior = handoff["observations"]
    require(set(prior) == set(requests), "reopen custody requires exactly four prior observation pins")
    observations = {role: (pinned_path(pin, role), pin["sha256"]) for role, pin in prior.items()}
    records, pins, lifetimes, derivative, request = reopen_evidence(requests, observations, locator)
    require(pins == prior and derivative == handoff["derivative"], "prior observation or derivative pin differs")
    require(
        derivative["sha256"] not in {pin["sha256"] for pin in custody["controls"].values()},
        "edited derivative matches an independent control's bytes",
    )
    raw_request = read_artifact(reopen_input, handoff["reopen_request"], "CandidateReopen.json", EXPECTATION_LIMIT)
    require(canonical_json(read_record(raw_request)) == canonical_json(request), "reopen request differs from the pinned derivative")
    reopened, reopen_pin, lifetime = observation(*candidate_reopen, request)
    require(lifetime not in lifetimes, "CandidateReopen reused an earlier owned SOLIDWORKS process")
    require(not ({"save_status", "derivative_sha256"} & reopened.keys()), "CandidateReopen must observe the derivative without editing")
    records["CandidateReopen"] = reopened
    pins["CandidateReopen"] = reopen_pin

    lifetimes.add(lifetime)
    if final_control is not None:
        final, final_pin, final_lifetime = observation(*final_control, requests["ControlAfter"])
        require(final_lifetime not in lifetimes, "final control reused an earlier owned SOLIDWORKS process")
        require(not ({"save_status", "derivative_sha256"} & final.keys()), "final control must be read only")
        lifetimes.add(final_lifetime)
        records["FinalControl"] = final
        pins["FinalControl"] = final_pin
    control_after_reopen = process_order(records)
    worker_custody = verify_workers(records, pins, {**requests, "CandidateReopen": request})
    sequence_pins = None
    if history:
        history_args = (history, sequence_root_sha256, sequence_sha256, phase_path, phase_pin,
                        reopen_input, reopen_input_sha256, pins, worker_custody)
        sequence_pins = validate_sequence(*history_args)
    points, initial, edited = expected_profile(custody, expectations, expectations_sha256)
    checks = compare_states(records, points, initial, edited)
    report = {
        "schema": "kit.sw2026.owner-measurement-comparison-handoff.v1",
        "stage": "owner_review_pending",
        "reopen_input": reopen_input_pin,
        "phase_inputs": phase_pin,
        "independent_expectations": {"path": str(expectations), "sha256": expectations_sha256},
        "observations": pins,
        "worker_custody": worker_custody,
        "derivative": derivative,
        "distinct_owned_processes": len(lifetimes),
        "control_after_reopen": control_after_reopen,
        "numeric_checks": checks,
        "write_verification": {"status": "pending"},
    }
    if sequence_pins is not None:
        report["sequence_root_decision"], report["sequence_decision"] = sequence_pins
    with TemporaryDirectory(prefix=".writer-owner-", dir=output.parent) as temp:
        staging = Path(temp) / "handoff"
        staging.mkdir()
        pin = write_artifact(staging, "OwnerHandoff.json", canonical_json(report))
        sync_directory(staging)
        if sequence_pins is not None:
            require(validate_sequence(*history_args) == sequence_pins, "sequence evidence changed during publication")
        exclusive_rename(staging, output)
        sync_directory(output.parent)
    return pin


def main(argv=None):
    parser = ArgumentParser(description="Compare five or six pinned SOLIDWORKS observations offline for owner review")
    parser.add_argument("--reopen-input", type=Path, required=True)
    parser.add_argument("--reopen-input-sha256", required=True)
    parser.add_argument("--candidate-reopen", nargs=2, metavar=("RECORD", "SHA256"), required=True)
    parser.add_argument("--final-control", nargs=2, metavar=("RECORD", "SHA256"))
    parser.add_argument("--expectations", type=Path, required=True)
    parser.add_argument("--expectations-sha256", required=True)
    parser.add_argument("--sequence-decision", type=Path)
    parser.add_argument("--sequence-sha256")
    parser.add_argument("--sequence-root-decision", type=Path)
    parser.add_argument("--sequence-root-sha256")
    parser.add_argument("--sequence-predecessor", type=Path, action="append", default=[],
                        help="intermediate Decision.json file, in order from root to final")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args(argv)
    try:
        record_path, record_sha256 = args.candidate_reopen
        pin = prepare_handoff(
            absolute(args.reopen_input), args.reopen_input_sha256, (absolute(record_path), record_sha256),
            absolute(args.expectations), args.expectations_sha256, absolute(args.output),
            (absolute(args.final_control[0]), args.final_control[1]) if args.final_control else None,
            absolute(args.sequence_decision) if args.sequence_decision else None, args.sequence_sha256,
            sequence_root=absolute(args.sequence_root_decision) if args.sequence_root_decision else None,
            sequence_root_sha256=args.sequence_root_sha256,
            sequence_predecessors=tuple(absolute(path) for path in args.sequence_predecessor),
        )
    except (OSError, ValueError, TypeError, KeyError, ArithmeticError, RuntimeError) as error:
        parser.exit(1, f"{parser.prog}: held: {error}\n")
    print(canonical_json(pin).decode("utf-8"), end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
