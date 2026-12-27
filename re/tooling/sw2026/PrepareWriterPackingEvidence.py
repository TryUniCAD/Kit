from argparse import ArgumentParser
from pathlib import Path, PureWindowsPath
import subprocess
from tempfile import TemporaryDirectory

from PrepareWriterOwnerHandoff import pinned_path, prepare_handoff
from PrepareWriterReopenInput import (
    EXPECTATION_LIMIT, NATIVE_LIMIT, RECORD_LIMIT, ROOT, absolute, canonical_json, check_directories,
    digest, exclusive_rename, exists, phase_inputs, read_pinned, read_record, sync_directory, write_artifact,
)
from VerifyWriterRebuilds import SEQUENCE_ANCHORS, retained_sequence, verify
from NativeAcceptance.Records import ReadBytes


def prepare(handoff_path, handoff_sha256, rebuild_path, rebuild_sha256, output, *, sequence_predecessors=()):
    if exists(output):
        raise FileExistsError("output already exists")
    check_directories(output)
    handoff_raw, handoff_pin = read_pinned(handoff_path, handoff_sha256, EXPECTATION_LIMIT, "owner handoff")
    rebuild_raw, rebuild_pin = read_pinned(rebuild_path, rebuild_sha256, EXPECTATION_LIMIT, "rebuild evidence")
    handoff = read_record(handoff_raw)
    rebuild = read_record(rebuild_raw)
    if handoff_path.name != "OwnerHandoff.json" or rebuild_path.name != "RebuildEvidence.json":
        raise ValueError("expected owner handoff and rebuild evidence filenames")
    if rebuild.get("owner_handoff") != handoff_pin or rebuild.get("stage") != "packing_prerequisite_only":
        raise ValueError("rebuild evidence does not bind the pending owner handoff")
    anchors, sequence = retained_sequence(handoff, sequence_predecessors)
    if {key: rebuild[key] for key in SEQUENCE_ANCHORS if key in rebuild} != anchors:
        raise ValueError("rebuild evidence does not bind the owner decision anchors")
    phase = pinned_path(handoff["phase_inputs"], "phase inputs")
    reopen = pinned_path(handoff["reopen_input"], "reopen input")
    expectations = Path(handoff["independent_expectations"]["path"])
    observations = handoff["observations"]
    custody, _, _ = phase_inputs(phase.parent, handoff["phase_inputs"]["sha256"])
    locator = Path(custody["candidate"]["native_locator"])
    inputs = (ROOT / "src", handoff_path.parent, rebuild_path.parent, phase.parent, reopen.parent,
              Path(custody["custody"]["bundle"]), *(Path(pin["path"]).parent for pin in observations.values()))
    if any(output.is_relative_to(path) for path in inputs) or locator.is_relative_to(output):
        raise ValueError("output must be separate from source and evidence directories")
    with TemporaryDirectory(prefix=".writer-packing-", dir=output.parent) as temp:
        scratch = Path(temp)
        def compare_owner(replay):
            prepare_handoff(
                reopen.parent, handoff["reopen_input"]["sha256"],
                (pinned_path(observations["CandidateReopen"], "reopen"), observations["CandidateReopen"]["sha256"]),
                expectations, handoff["independent_expectations"]["sha256"], replay,
                (pinned_path(observations["FinalControl"], "final control"), observations["FinalControl"]["sha256"]),
                **sequence,
            )
            if ReadBytes(replay / "OwnerHandoff.json", EXPECTATION_LIMIT) != handoff_raw:
                raise ValueError("owner comparison replay differs from the pinned handoff")

        compare_owner(scratch / "before")
        regenerated = scratch / "rebuild"
        verify(handoff_path, handoff_sha256, regenerated, sequence_predecessors=sequence_predecessors)
        if ReadBytes(regenerated / "RebuildEvidence.json", EXPECTATION_LIMIT) != rebuild_raw:
            raise ValueError("isolated rebuild verification differs from the pinned evidence")
        name = PureWindowsPath(rebuild["native_locator"]).name
        for build in rebuild["builds"]:
            for filename, limit, key in ((name, NATIVE_LIMIT, "candidate_sha256"),
                                         ("Candidate.json", EXPECTATION_LIMIT, "manifest_sha256")):
                original = ReadBytes(rebuild_path.parent / build["directory"] / filename, limit)
                repeated = ReadBytes(regenerated / build["directory"] / filename, limit)
                if original != repeated or digest(original) != build[key]:
                    raise ValueError(f"retained {build['directory']}/{filename} differs from regeneration")
        phases = {}
        starts = {}
        check_count = 0
        for role, pin in observations.items():
            raw, actual = read_pinned(pinned_path(pin, role), pin["sha256"], RECORD_LIMIT, role)
            if actual != pin:
                raise ValueError(f"{role} observation pin differs")
            row = read_record(raw)
            starts[role] = int(row["oracle_identity"]["started"].removeprefix("windows:"))
            check_count += sum(handoff["numeric_checks"][role].values())
            phases[role] = {"observation": pin, "observer_role": row["role"],
                            "oracle_identity": row["oracle_identity"], "exit": row["exit"], "worker_custody": handoff["worker_custody"][role],
                            "source_sha256": row["source_sha256"], "states": row["states"],
                            "numeric_checks": handoff["numeric_checks"][role]}
        ordered = sorted(phases, key=starts.__getitem__)
        if ordered != ["ControlBefore", "EditControl", "CandidateGenerated", "ControlAfter", "CandidateReopen", "FinalControl"]:
            raise ValueError("the intermediate control must precede the fresh reopen and the final control must follow it")
        result = {
            "schema": "kit.sw2026.owner-measurement-packing-evidence.v1",
            "stage": "packing_held", "owner_handoff": handoff_pin, "rebuild_evidence": rebuild_pin,
            "candidate_sha256": rebuild["builds"][0]["candidate_sha256"],
            "derivative": handoff["derivative"], "phases": phases,
            "phase_order": ordered, "numeric_checks": check_count,
            "holds": ["legacy packer requires its own five-phase observer result and custody layout; "
                      "six-phase owner evidence is not that attestation"],
            "write_verification": {"status": "pending"},
            **anchors,
        }
        staging = scratch / "output"
        staging.mkdir()
        pin = write_artifact(staging, "PackingEvidence.json", canonical_json(result))
        sync_directory(staging)
        compare_owner(scratch / "after")
        exclusive_rename(staging, output)
        sync_directory(output.parent)
    return pin


def main():
    parser = ArgumentParser(description="Reverify and normalize owner evidence without fabricating a packer attestation")
    for name in ("handoff", "rebuild", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    for name in ("handoff-sha256", "rebuild-sha256"):
        parser.add_argument("--" + name, required=True)
    parser.add_argument("--sequence-predecessor", type=Path, action="append", default=[],
                        help="intermediate Decision.json file, in order from root to final")
    args = parser.parse_args()
    try:
        pin = prepare(absolute(args.handoff), args.handoff_sha256, absolute(args.rebuild), args.rebuild_sha256,
                      absolute(args.output),
                      sequence_predecessors=tuple(absolute(path) for path in args.sequence_predecessor))
    except (OSError, ValueError, TypeError, KeyError, ArithmeticError, RuntimeError, subprocess.SubprocessError) as error:
        parser.exit(1, f"{parser.prog}: held: {error}\n")
    print(canonical_json(pin).decode(), end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
