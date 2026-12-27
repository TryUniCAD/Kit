# SPDX-License-Identifier: MIT

from argparse import ArgumentParser
from pathlib import Path
from re import fullmatch
import sys

sys.dont_write_bytecode = True

from SelectWriterPhase import ORDER
from PrepareWriterReopenInput import (
    EXPECTATION_LIMIT, RECORD_LIMIT, ReadBytes, absolute, canonical_json, check_directories,
    digest, observation, read_pinned, read_record, require_sha256,
)
from EncoderRoundTrip.Artifacts import require_directory
from VerifyWriterDecisionHistory import replay_history
from VerifyWriterWorkerCustody import timestamp, verify_worker


SCHEMA = "kit.sw2026.writer-dispatch-journal.v1"
TERMINAL = "SequenceCompleted.json"
COMPLETE = "observations_complete_pending_owner_review"


def same(actual, expected, label):
    if canonical_json(actual) != canonical_json(expected):
        raise ValueError(f"{label} differs from retained evidence")


def read_event(path, expected_pin):
    if type(expected_pin) is not dict or set(expected_pin) != {"path", "sha256", "bytes"}:
        raise ValueError(f"{path.name} requires a complete event pin")
    if expected_pin["path"] != str(path):
        raise ValueError(f"{path.name} points outside its journal position")
    raw, pin = read_pinned(path, expected_pin["sha256"], EXPECTATION_LIMIT, path.name)
    same(pin, expected_pin, f"{path.name} pin")
    return read_record(raw)


def check_inventory(directory):
    require_directory(directory)
    expected = {TERMINAL}
    for ordinal in range(1, len(ORDER) + 1):
        expected.update({f"{ordinal:02d}-Started.json", f"{ordinal:02d}-Completed.json"})
    actual = {entry.name for entry in directory.iterdir()}
    if actual != expected:
        raise ValueError(f"journal inventory differs (missing={sorted(expected - actual)}, extra={sorted(actual - expected)})")


def replay_dispatch_journal(path, sha256, *, root_sha256, final_sha256):
    path = Path(path)
    directory = path.parent
    if not path.is_absolute() or ".." in path.parts or path.name != TERMINAL or directory.name != "DispatchJournal":
        raise ValueError(f"expected an absolute DispatchJournal/{TERMINAL} path")
    require_sha256(sha256, "independent terminal journal")
    require_sha256(root_sha256, "independent root decision")
    require_sha256(final_sha256, "independent final decision")
    check_directories(path)
    check_inventory(directory)
    raw, journal_pin = read_pinned(path, sha256, EXPECTATION_LIMIT, "terminal dispatch journal")
    terminal = read_record(raw)
    attempt = terminal.get("attempt_id")
    if type(attempt) is not str or not fullmatch(r"[a-f0-9]{32}", attempt):
        raise ValueError("invalid dispatch attempt ID")
    dispatches = terminal.get("dispatches")
    if type(dispatches) is not list or len(dispatches) != len(ORDER):
        raise ValueError("terminal journal requires six ordered completion pins")

    output = directory.parent
    paths = tuple(output / f"Decision{index:02d}" / "Decision.json" for index in range(len(ORDER) + 2))
    final_raw, _ = read_pinned(paths[-1], final_sha256, EXPECTATION_LIMIT, "final sequence decision")
    final = read_record(final_raw)
    rows = final.get("observations")
    if type(rows) is not list or len(rows) != len(ORDER) or any(
        type(row) is not dict or set(row) != {"role", "request", "record", "custody"}
        or row["role"] != role for role, row in zip(ORDER, rows, strict=True)
    ):
        raise ValueError("final decision requires exactly six ordered observation rows")
    requests = {row["role"]: row["request"] for row in rows}
    same(requests.pop("FinalControl"), requests["ControlAfter"], "final control request")
    history = replay_history(
        paths, root_sha256, final_sha256, final["phase_inputs"], rows, requests, require_reopen_transition=True,
    )
    same(terminal, {
        "schema": SCHEMA, "event": "sequence_completed", "attempt_id": attempt, "decision": history[-1],
        "dispatches": dispatches, "status": COMPLETE, "write_verification": "pending", "capture_authorized": False,
    }, "terminal journal")

    seen_targets = set()
    bindings = []
    previous_dispatch_end = previous_worker_end = None
    reopen_index = ORDER.index("CandidateReopen")
    for index, (role, row, completion_pin) in enumerate(zip(ORDER, rows, dispatches, strict=True)):
        ordinal = index + 1
        prefix = {"schema": SCHEMA, "attempt_id": attempt, "ordinal": ordinal, "role": role}
        decision_index = index + (index >= reopen_index)
        completion = read_event(directory / f"{ordinal:02d}-Completed.json", completion_pin)
        start = read_event(directory / f"{ordinal:02d}-Started.json", completion["start"])

        record_path = Path(row["record"]["path"])
        target = record_path.parent
        if (record_path.name != "Record.json" or target.parent != output
                or not target.name.startswith(role + "-") or target in seen_targets):
            raise ValueError(f"{role} requires a distinct worker directory in this attempt")
        seen_targets.add(target)

        request = row["request"]
        if request["role"] != ("ControlAfter" if role == "FinalControl" else role):
            raise ValueError(f"{role} has the wrong worker request role")
        request_raw = canonical_json(request)
        same(start, {
            **prefix, "event": "dispatch_started", "target": str(target), "decision": history[decision_index],
            "request": {"sha256": digest(request_raw), "bytes": len(request_raw)}, "started_utc": start["started_utc"],
        }, f"{role} start")
        bindings.append({
            "ordinal": ordinal, "role": role, "target": str(target),
            "request_sha256": start["request"]["sha256"], "decision": start["decision"],
        })

        record, record_pin, _ = observation(record_path, row["record"]["sha256"], request)
        same(record_pin, row["record"], f"{role} record pin")
        custody_pin, (worker_start, worker_end) = verify_worker(record_path, request, record, record_pin)
        same(custody_pin, row["custody"], f"{role} custody pin")
        raw_custody, _ = read_pinned(
            target / "Custody.json", custody_pin["sha256"], EXPECTATION_LIMIT, f"{role} custody",
        )
        log_path = target / "Worker.log"
        log = ReadBytes(log_path, RECORD_LIMIT)
        log_pin = {"path": str(log_path), "sha256": digest(log), "bytes": len(log)}
        same(log_pin["sha256"], read_record(raw_custody)["worker_log_sha256"], f"{role} worker log digest")
        same(completion, {
            **prefix, "event": "dispatch_completed", "start": completion["start"],
            "completed_utc": completion["completed_utc"], "accepting_decision": history[decision_index + 1],
            "record": record_pin, "log": log_pin, "custody": custody_pin,
        }, f"{role} completion")

        started = timestamp(start["started_utc"])
        ended = timestamp(completion["completed_utc"])
        if not started <= worker_start < worker_end <= ended:
            raise ValueError(f"{role} worker lifetime falls outside the dispatch interval")
        if previous_dispatch_end is not None and (previous_dispatch_end > started or previous_worker_end >= worker_start):
            raise ValueError(f"{role} dispatch or worker intervals overlap or are out of order")
        previous_dispatch_end, previous_worker_end = ended, worker_end

    check_inventory(directory)
    report = {
        "status": "dispatch_journal_verified", "attempt_id": attempt, "dispatch_journal": journal_pin,
        "root_decision": history[0], "final_decision": history[-1], "roles": ORDER,
        "sequence_status": COMPLETE, "write_verification": "pending", "capture_authorized": False,
    }
    return report, final["phase_inputs"], bindings


def verify_dispatch_journal(path, sha256, *, root_sha256, final_sha256):
    report, _, _ = replay_dispatch_journal(path, sha256, root_sha256=root_sha256, final_sha256=final_sha256)
    return report


def main(argv=None):
    parser = ArgumentParser(description="Replay a separately pinned writer dispatch journal offline")
    parser.add_argument("--journal", required=True, type=Path, help=f"path to DispatchJournal/{TERMINAL}")
    parser.add_argument("--journal-sha256", required=True, help="independently retained terminal event digest")
    parser.add_argument("--sequence-root-sha256", required=True)
    parser.add_argument("--sequence-sha256", required=True, help="independently retained final decision digest")
    args = parser.parse_args(argv)
    try:
        report = verify_dispatch_journal(
            absolute(args.journal), args.journal_sha256,
            root_sha256=args.sequence_root_sha256, final_sha256=args.sequence_sha256,
        )
    except (OSError, ValueError, TypeError, KeyError, ArithmeticError, RuntimeError, AttributeError) as error:
        parser.exit(1, f"{parser.prog}: held: {error}\n")
    print(canonical_json(report).decode("utf-8"), end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
