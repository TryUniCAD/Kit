from argparse import ArgumentParser
from json import dumps
import os
from pathlib import Path, PureWindowsPath
import subprocess
import sys
from tempfile import TemporaryDirectory

from PrepareWriterOwnerHandoff import pinned_path, process_order
from PrepareWriterPhaseInputs import verify_bundle
from PrepareWriterReopenInput import (
    EXPECTATION_LIMIT, NATIVE_LIMIT, ROOT, absolute, canonical_json, check_directories,
    digest, exclusive_rename, exists, observation, phase_inputs, read_artifact,
    read_pinned, read_record, reopen_evidence, sync_directory, write_artifact,
)
from VerifyWriterWorkerCustody import verify_workers
from NativeAcceptance.Records import ReadBytes


def worker(neutral, expectations, locator, epoch, output):
    from PrepareWriterMeasurementRequest import candidate_evidence

    raw = ReadBytes(neutral, 64 * 1024 * 1024)
    expected = read_record(ReadBytes(expectations, EXPECTATION_LIMIT))
    archive, manifest = candidate_evidence(raw, expected, locator, epoch)
    output.mkdir()
    write_artifact(output, PureWindowsPath(locator).name, archive)
    write_artifact(output, "Candidate.json", (dumps(manifest, sort_keys=True, indent=2, allow_nan=False) + "\n").encode("utf-8"))


def verify(handoff_path, handoff_sha256, output):
    if os.name != "nt":
        raise ValueError("owner evidence requires its original Windows paths")
    if exists(output):
        raise FileExistsError("output already exists")
    check_directories(output)
    raw, handoff_pin = read_pinned(handoff_path, handoff_sha256, EXPECTATION_LIMIT, "owner handoff")
    handoff = read_record(raw)
    roles = {"ControlBefore", "EditControl", "CandidateGenerated", "ControlAfter", "CandidateReopen", "FinalControl"}
    if (handoff["schema"] != "kit.sw2026.owner-measurement-comparison-handoff.v1"
            or handoff["stage"] != "owner_review_pending" or handoff["write_verification"] != {"status": "pending"}
            or handoff["control_after_reopen"] is not True or handoff["distinct_owned_processes"] != 6
            or set(handoff["observations"]) != roles or set(handoff["worker_custody"]) != roles):
        raise ValueError("a six-phase pending owner handoff is required")
    phase_path = pinned_path(handoff["phase_inputs"], "phase inputs")
    custody, phase_pin, requests = phase_inputs(phase_path.parent, handoff["phase_inputs"]["sha256"])
    if phase_path.name != "PhaseInputs.json" or phase_pin != handoff["phase_inputs"]:
        raise ValueError("phase custody pin differs")
    bundle = Path(custody["custody"]["bundle"])
    locator = Path(custody["candidate"]["native_locator"])
    if any(output.is_relative_to(path) for path in (ROOT / "src", bundle, phase_path.parent, handoff_path.parent)) or locator.is_relative_to(output):
        raise ValueError("output must be separate from inputs and the encoded locator")
    expected_pin = handoff["independent_expectations"]
    expectations = Path(expected_pin["path"])
    if (expected_pin != {"path": custody["custody"]["expectations_path"], "sha256": custody["custody"]["expectations_sha256"]}):
        raise ValueError("independent expectations differ from phase custody")
    request, candidate_path = verify_bundle(bundle, custody["custody"]["request_sha256"], expectations, expected_pin["sha256"])
    candidate = custody["candidate"]
    expected_candidate = {**request["preparation"]["candidate"], "path": str(candidate_path),
                          "native_locator": request["native_locator"], "written_at": request["written_at"],
                          "offline_regeneration": "byte_identical"}
    if candidate != expected_candidate or request["preparation"] != custody["custody"]["preparation"]:
        raise ValueError("candidate locator, epoch or preparation pins differ")
    observations = handoff["observations"]
    prior = {role: (pinned_path(observations[role], role), observations[role]["sha256"]) for role in requests}
    records, pins, lifetimes, derivative, reopen = reopen_evidence(requests, prior, locator)
    if derivative != handoff["derivative"]:
        raise ValueError("derivative pin differs")
    for role, request_row in (("CandidateReopen", reopen), ("FinalControl", requests["ControlAfter"])):
        pin = observations[role]
        row, actual, lifetime = observation(pinned_path(pin, role), pin["sha256"], request_row)
        if actual != pin or lifetime in lifetimes or {"save_status", "derivative_sha256"} & row.keys():
            raise ValueError("reopen or final control evidence differs")
        records[role], pins[role] = row, actual
        lifetimes.add(lifetime)
    if pins != observations or not process_order(records):
        raise ValueError("observation pins or process order differ")
    workers = verify_workers(records, pins, {**requests, "CandidateReopen": reopen})
    if workers != handoff["worker_custody"]:
        raise ValueError("worker custody differs from the owner handoff")
    candidate_bytes = ReadBytes(candidate_path, NATIVE_LIMIT)
    manifest_bytes = read_artifact(bundle, request["preparation"]["manifest"], "Candidate.json", EXPECTATION_LIMIT)
    if digest(candidate_bytes) != candidate["sha256"] or len(candidate_bytes) != candidate["bytes"]:
        raise ValueError("candidate bytes differ from phase custody")
    with TemporaryDirectory(prefix=".writer-rebuild-", dir=output.parent) as temp:
        staging = Path(temp) / "evidence"
        staging.mkdir()
        builds = []
        for label in ("BuildA", "BuildB"):
            target = staging / label
            command = [sys.executable, "-B", str(Path(__file__).resolve()), "--worker", "--neutral", str(bundle / "Neutral.json"),
                       "--expectations", str(bundle / "Expectations.json"), "--native-locator", request["native_locator"],
                       "--written-at", str(request["written_at"]), "--output", str(target)]
            result = subprocess.run(command, stdin=subprocess.DEVNULL, capture_output=True, timeout=300, check=False)
            if result.returncode != 0:
                raise ValueError(f"{label} guarded generation failed: {result.stderr.decode('utf-8', 'replace')}")
            archive = ReadBytes(target / PureWindowsPath(request["native_locator"]).name, NATIVE_LIMIT)
            manifest = ReadBytes(target / "Candidate.json", EXPECTATION_LIMIT)
            if archive != candidate_bytes or manifest != manifest_bytes or digest(archive) != candidate["sha256"]:
                raise ValueError(f"{label} differs from the measured candidate or manifest")
            builds.append({"directory": label, "candidate_sha256": digest(archive), "candidate_bytes": len(archive), "manifest_sha256": digest(manifest)})
        report = {"schema": "kit.sw2026.owner-measurement-rebuild-evidence.v1", "stage": "packing_prerequisite_only",
                  "owner_handoff": handoff_pin, "phase_inputs": phase_pin, "request_sha256": custody["custody"]["request_sha256"],
                  "neutral_sha256": request["preparation"]["neutral"]["sha256"], "native_locator": request["native_locator"],
                  "written_at": request["written_at"], "builds": builds, "worker_custody": workers,
                  "write_verification": {"status": "pending"}}
        pin = write_artifact(staging, "RebuildEvidence.json", canonical_json(report))
        sync_directory(staging)
        exclusive_rename(staging, output)
        sync_directory(output.parent)
    return pin


def main():
    parser = ArgumentParser(description="Verify two isolated guarded writer rebuilds against a six-phase owner handoff")
    parser.add_argument("--worker", action="store_true", help="internal generation worker")
    parser.add_argument("--handoff", type=Path)
    parser.add_argument("--handoff-sha256")
    parser.add_argument("--neutral", type=Path)
    parser.add_argument("--expectations", type=Path)
    parser.add_argument("--native-locator")
    parser.add_argument("--written-at", type=int)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    try:
        if args.worker:
            if None in (args.neutral, args.expectations, args.native_locator, args.written_at):
                raise ValueError("worker inputs are required")
            worker(args.neutral, args.expectations, args.native_locator, args.written_at, args.output)
        else:
            if args.handoff is None or args.handoff_sha256 is None:
                raise ValueError("handoff and its SHA-256 are required")
            print(canonical_json(verify(absolute(args.handoff), args.handoff_sha256, absolute(args.output))).decode(), end="")
    except (OSError, ValueError, TypeError, KeyError, ArithmeticError, RuntimeError, subprocess.SubprocessError) as error:
        parser.exit(1, f"{parser.prog}: held: {error}\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
