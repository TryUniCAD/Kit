from argparse import ArgumentParser
from itertools import pairwise
from math import isclose, isfinite
import os
from pathlib import Path
from re import fullmatch
from tempfile import TemporaryDirectory

from PrepareWriterPhaseInputs import (
    EXPECTATION_LIMIT,
    NATIVE_LIMIT,
    ROOT,
    ReadBytes,
    canonical_json,
    check_directories,
    digest,
    exclusive_rename,
    exists,
    read_artifact,
    read_record,
    require_sha256,
    sync_directory,
    verify,
    write_artifact,
)
from EncoderRoundTrip.Artifacts import RECORD_LIMIT, absolute


ROLES = ("ControlBefore", "EditControl", "CandidateGenerated", "ControlAfter")


def read_pinned(path, sha256, limit, label):
    check_directories(path)
    raw = verify(ReadBytes(path, limit), sha256, label)
    return raw, {"path": str(path), "sha256": sha256, "bytes": len(raw)}


def phase_inputs(folder, sha256):
    raw, receipt = read_pinned(folder / "PhaseInputs.json", sha256, EXPECTATION_LIMIT, "phase custody")
    custody = read_record(raw)
    if (
        custody["schema"] != "kit.sw2026.owner-measurement-phase-inputs.v1"
        or custody["stage"] != "awaiting_native_measurement"
        or custody["write_verification"] != {"status": "pending", "candidate_reopen": "awaiting_saved_derivative"}
        or set(custody["phase_requests"]) != set(ROLES)
    ):
        raise ValueError("expected four pending owner phase requests")
    method = custody["custody"]["observer_sha256"]
    verify(ReadBytes(Path(__file__).with_name("ObserveEncoderRoundTrip.py"), EXPECTATION_LIMIT), method, "observer code")
    inputs = {
        role: read_record(read_artifact(folder, custody["phase_requests"][role], role + ".json", EXPECTATION_LIMIT))
        for role in ROLES
    }
    candidate = inputs["CandidateGenerated"]
    executable = Path(candidate["executable"])
    if not executable.is_absolute() or executable.suffix.casefold() != ".exe":
        raise ValueError("phase requests require an absolute SOLIDWORKS executable path")
    require_sha256(candidate["executable_sha256"], "SOLIDWORKS executable")
    original, edited = custody["controls"]["original"], custody["controls"]["edited"]
    candidate_source = custody["candidate"]
    initial_depth, edited_depth = (custody["expected_depths_mm"][key] for key in ("initial", "edited"))
    if any(type(depth) not in (int, float) or not isfinite(depth) or depth <= 0
           for depth in (initial_depth, edited_depth)) or initial_depth == edited_depth:
        raise ValueError("phase custody requires distinct positive initial and edited depths")
    for role, source, edit in zip(
        ROLES, (original, edited, candidate_source, original), (None, None, edited_depth * 0.001, None), strict=True
    ):
        if not Path(source["path"]).is_absolute():
            raise ValueError(f"{role} requires an absolute source path")
        require_sha256(source["sha256"], role)
        expected = {
            "role": role, "operation": "measure", "source": source["path"], "source_sha256": source["sha256"],
            "edit_depth_m": edit, "executable": str(executable), "executable_sha256": candidate["executable_sha256"],
        }
        if canonical_json(inputs[role]) != canonical_json(expected):
            raise ValueError(f"{role} request differs from the phase custody")
    return custody, receipt, inputs


def owned_lifetime(record, request):
    peer, exit_record = record["oracle_identity"], record["exit"]
    pid, started = peer["pid"], peer["started"]
    if (
        type(pid) is not int or not 0 < pid <= 0xFFFFFFFF
        or type(started) is not str or not fullmatch(r"windows:[1-9][0-9]{0,19}", started)
        or peer["sha256"] != request["executable_sha256"]
        or exit_record["observation"] != "windows_process_exit_handle"
        or type(exit_record["pid"]) is not int or exit_record["pid"] != pid
        or exit_record["started"] != started
        or type(exit_record["exit_code"]) is not int or exit_record["exit_code"] != 0
        or type(exit_record["exit_filetime"]) is not int
        or not int(started.removeprefix("windows:")) < exit_record["exit_filetime"] <= 0xFFFFFFFFFFFFFFFF
    ):
        raise ValueError(f"{request['role']} lacks a normal exit for its pinned SOLIDWORKS process")
    return pid, started


def observation(path, sha256, request):
    role = request["role"]
    if path.suffix.casefold() != ".json":
        raise ValueError(f"{role} requires an observer JSON output")
    raw, pin = read_pinned(path, sha256, RECORD_LIMIT, role + " observation")
    record = read_record(raw)
    if (
        record["role"] != role or record["passed"] is not True
        or record["source_sha256"] != request["source_sha256"]
        or "error" in record or "cleanup_error" in record
        or any(type(record[key]) is not int or record[key] != 0 for key in ("open_errors", "open_warnings"))
    ):
        raise ValueError(f"{role} lacks a successful observation of its pinned source")
    state_names = {"Initial", "Rebuilt"}
    if role == "CandidateGenerated":
        state_names.add("Edited")
    states = record["states"]
    if type(states) is not dict or set(states) != state_names or any(
        type(state) is not dict or not state for state in states.values()
    ):
        raise ValueError(f"{role} lacks the expected observation states")
    return record, pin, owned_lifetime(record, request)


def reopen_evidence(requests, observations, locator):
    observed = {}
    records = {}
    lifetimes = set()
    for role in ROLES:
        path, sha256 = observations[role]
        record, pin, lifetime = observation(path, sha256, requests[role])
        if lifetime in lifetimes:
            raise ValueError(f"{role} reused an earlier owned SOLIDWORKS process")
        lifetimes.add(lifetime)
        observed[role] = pin
        records[role] = record

    for previous_role, role in pairwise(ROLES):
        previous_exit = records[previous_role]["exit"]["exit_filetime"]
        started = int(records[role]["oracle_identity"]["started"].removeprefix("windows:"))
        if started <= previous_exit:
            raise ValueError(f"{role} must start after {previous_role} exits")

    generated = records["CandidateGenerated"]
    candidate = requests["CandidateGenerated"]
    save = generated["save_status"]
    depth = generated["states"]["Edited"]["depth_m"]
    if (
        save["saved"] is not True
        or any(type(save[key]) is not int or save[key] != 0 for key in ("errors", "warnings"))
        or type(depth) not in (int, float) or not isclose(depth, candidate["edit_depth_m"], rel_tol=1e-8, abs_tol=1e-12)
    ):
        raise ValueError("candidate observation lacks a clean save at the requested edited depth")
    derivative = Path(observed["CandidateGenerated"]["path"]).with_name("Edited.SLDPRT")
    derivative_sha256 = generated["derivative_sha256"]
    if derivative in {locator, *(Path(request["source"]) for request in requests.values())} or (
        derivative_sha256 == candidate["source_sha256"]
    ):
        raise ValueError("edited derivative must be separate from the original phase inputs")
    _, derivative_pin = read_pinned(derivative, derivative_sha256, NATIVE_LIMIT, "edited derivative")
    reopen = {
        **candidate, "role": "CandidateReopen", "source": str(derivative),
        "source_sha256": derivative_sha256, "edit_depth_m": None,
    }
    return records, observed, lifetimes, derivative_pin, reopen


def prepare_reopen(folder, phase_sha256, observations, output):
    if os.name != "nt":
        raise ValueError("reopen preparation requires the Windows paths used by the observer")
    if exists(output):
        raise FileExistsError("reopen output already exists")
    check_directories(output)
    custody, phase_pin, requests = phase_inputs(folder, phase_sha256)
    bundle = Path(custody["custody"]["bundle"])
    locator = Path(custody["candidate"]["native_locator"])
    if any(output.is_relative_to(path) for path in (ROOT / "src", folder, bundle)) or locator.is_relative_to(output):
        raise ValueError("reopen output must exclude the source tree, existing inputs and encoded candidate locator")
    _, observed, _, derivative_pin, reopen = reopen_evidence(requests, observations, locator)
    with TemporaryDirectory(prefix=".writer-reopen-", dir=output.parent) as temp:
        staging = Path(temp) / "handoff"
        staging.mkdir()
        reopen_pin = write_artifact(staging, "CandidateReopen.json", canonical_json(reopen))
        handoff = {
            "schema": "kit.sw2026.owner-measurement-reopen-input.v1",
            "stage": "awaiting_fresh_reopen",
            "phase_inputs": phase_pin,
            "observations": observed,
            "derivative": derivative_pin,
            "reopen_request": reopen_pin,
            "write_verification": {"status": "pending"},
        }
        pin = write_artifact(staging, "ReopenInput.json", canonical_json(handoff))
        sync_directory(staging)
        exclusive_rename(staging, output)
        sync_directory(output.parent)
    return pin


def main(argv=None):
    parser = ArgumentParser(description="Prepare the fresh SOLIDWORKS candidate reopen request offline")
    parser.add_argument("--phase-inputs", type=Path, required=True)
    parser.add_argument("--phase-inputs-sha256", required=True)
    for role, option in zip(
        ROLES, ("control-before", "edit-control", "candidate-generated", "control-after"), strict=True
    ):
        parser.add_argument("--" + option, dest=role, nargs=2, metavar=("RECORD", "SHA256"), required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args(argv)
    try:
        observations = {
            role: (absolute(getattr(args, role)[0]), getattr(args, role)[1]) for role in ROLES
        }
        pin = prepare_reopen(absolute(args.phase_inputs), args.phase_inputs_sha256, observations, absolute(args.output))
    except (OSError, ValueError, TypeError, KeyError, OverflowError, RuntimeError) as error:
        parser.exit(1, f"{parser.prog}: held: {error}\n")
    print(canonical_json(pin).decode("utf-8"), end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
