# SPDX-License-Identifier: MIT
"""Run one offline writer sequence using an explicitly supplied execution adapter."""

from contextlib import nullcontext
from datetime import datetime, timezone
from pathlib import Path
from tempfile import mkdtemp
from types import SimpleNamespace
from uuid import uuid4

from PrepareWriterReopenInput import (
    EXPECTATION_LIMIT,
    RECORD_LIMIT,
    ReadBytes,
    canonical_json,
    check_directories,
    digest as sha256_bytes,
    prepare_reopen,
    read_pinned,
    read_record,
    sync_directory,
)
from ApplicationWorkers.ApplicationProtocol import write_new
from SelectWriterPhase import ORDER, sequence
from VerifyWriterWorkerCustody import timestamp


def content_pin(raw):
    return {"sha256": sha256_bytes(raw), "bytes": len(raw)}


def retained_record(pin):
    raw, current = read_pinned(Path(pin["path"]), pin["sha256"], EXPECTATION_LIMIT, "retained decision")
    if current != pin:
        raise ValueError("retained decision changed")
    return read_record(raw)


def run_sequence(phase_inputs, phase_sha256, output, execute, *, journal=False, pass_dispatch_pins=False):
    """Run a fresh sequence with optional parent dispatch evidence."""
    if pass_dispatch_pins and not journal:
        raise ValueError("dispatch pins require journaling")
    phase_inputs = Path(phase_inputs).resolve(strict=True)
    output = Path(output).absolute()
    if output.exists() or output.is_symlink():
        raise FileExistsError("sequence output already exists; interrupted history cannot resume")
    check_directories(output)
    output.mkdir()
    history = []
    worker_files = []
    worker_logs = []
    journal_pins = []
    dispatches = []
    if journal:
        journal_directory = output / "DispatchJournal"
        journal_directory.mkdir()
        sync_directory(output)
        sync_directory(output.parent)
        attempt_id = uuid4().hex

    def publish_event(name, event, **fields):
        path = journal_directory / name
        check_directories(path)
        raw = canonical_json({
            "schema": "kit.sw2026.writer-dispatch-journal.v1",
            "event": event,
            "attempt_id": attempt_id,
            **fields,
        })
        write_new(path, raw)
        pin = {"path": str(path), **content_pin(raw)}
        journal_pins.append(pin)
        return pin

    def check_history():
        for path, digest in worker_files:
            read_pinned(path, digest, EXPECTATION_LIMIT, "worker custody")
        for pin in worker_logs:
            log = Path(pin["path"])
            check_directories(log)
            current = {"path": str(log), **content_pin(ReadBytes(log, RECORD_LIMIT))}
            if current != pin:
                raise ValueError("retained worker log changed")
        for pin in history:
            _, current = read_pinned(Path(pin["path"]), pin["sha256"], EXPECTATION_LIMIT, "retained decision")
            if current != pin:
                raise ValueError("retained decision changed")
        for pin in journal_pins:
            _, current = read_pinned(Path(pin["path"]), pin["sha256"], EXPECTATION_LIMIT, "dispatch journal")
            if current != pin:
                raise ValueError("retained dispatch journal changed")

    entries = []
    previous = None
    reopen = None
    reopen_sha = None
    number = 0

    def decide():
        nonlocal previous, number
        check_history()
        args = SimpleNamespace(
            phase_inputs=str(phase_inputs), phase_sha256=phase_sha256,
            record=entries[:], reopen_input=str(reopen) if reopen else None,
            reopen_sha256=reopen_sha, prior_decision=previous["path"] if previous else None,
            prior_sha256=previous["sha256"] if previous else None,
            sequence_output=str(output / ("Decision%02d" % number)),
        )
        result = sequence(args)
        previous = result["sequence_decision"]
        history.append(previous.copy())
        check_history()
        number += 1
        return result

    decision = decide()
    for index, role in enumerate(ORDER):
        if decision.get("status") == "prepare_reopen_input":
            if index != 4:
                raise ValueError("unexpected reopen preparation")
            reopen = output / "ReopenInput"
            pins = {name: (Path(path), sha) for name, path, sha in entries}
            pin = prepare_reopen(phase_inputs, phase_sha256, pins, reopen)
            reopen_sha = pin["sha256"]
            decision = decide()
        if decision.get("status") != "phase_ready" or decision.get("next_phase") != role:
            raise ValueError("selector did not return the expected next phase")
        target = Path(mkdtemp(prefix=role + "-", dir=output))
        started_utc = datetime.now(timezone.utc).isoformat()
        started = timestamp(started_utc)
        if journal:
            ordinal = index + 1
            request_pin = content_pin(canonical_json(decision["request"]))
            start_pin = publish_event(
                f"{ordinal:02d}-Started.json", "dispatch_started",
                ordinal=ordinal, role=role, target=str(target), decision=previous,
                request=request_pin, started_utc=started_utc,
            )
        if pass_dispatch_pins:
            scope = execute(
                role, decision["request"], target, decision_pin=previous.copy(), start_pin=start_pin.copy(),
            )
        else:
            scope = nullcontext(execute(role, decision["request"], target))
        accepted_phase = False
        with scope as (record, digest):
            completed_utc = datetime.now(timezone.utc).isoformat()
            ended = timestamp(completed_utc)
            if not isinstance(record, (str, Path)) or not isinstance(digest, str):
                raise ValueError("adapter must return a record and independent digest")
            expected = target / "Record.json"
            if Path(record) != expected or expected.resolve(strict=True) != expected:
                raise ValueError("record must belong to this fresh phase directory")
            check_directories(expected)
            custody_path = target / "Custody.json"
            raw = ReadBytes(custody_path, EXPECTATION_LIMIT)
            custody = read_record(raw)
            if not started <= timestamp(custody["worker_started_utc"]) < timestamp(custody["worker_ended_utc"]) <= ended:
                raise ValueError("worker lifetime outside current phase")
            worker_files.append((custody_path, sha256_bytes(raw)))
            entries.append((role, str(expected), digest))
            decision = decide()
            if journal:
                accepted = retained_record(previous)["observations"][-1]
                custody_pin = {"path": str(custody_path), **content_pin(raw)}
                if (
                    accepted["role"] != role
                    or accepted["record"]["path"] != str(expected)
                    or accepted["record"]["sha256"] != digest
                    or accepted["custody"] != custody_pin
                    or content_pin(canonical_json(accepted["request"])) != request_pin
                ):
                    raise ValueError("accepted observation differs from dispatch")
                log_path = target / "Worker.log"
                log_pin = {"path": str(log_path), **content_pin(ReadBytes(log_path, RECORD_LIMIT))}
                if log_pin["sha256"] != custody["worker_log_sha256"]:
                    raise ValueError("worker log changed after observation acceptance")
                worker_logs.append(log_pin)
                dispatches.append(publish_event(
                    f"{ordinal:02d}-Completed.json", "dispatch_completed",
                    ordinal=ordinal, role=role, start=start_pin, completed_utc=completed_utc,
                    accepting_decision=previous, record=accepted["record"], log=log_pin, custody=custody_pin,
                ))
            accepted_phase = True
        if not accepted_phase:
            raise ValueError("admission suppressed a failed dispatch")
    if decision.get("status") != "observations_complete_pending_owner_review":
        raise ValueError("sequence did not finish in pending owner review")
    result = {
        "decision": previous, "history": history, "status": decision["status"],
        "reopen_input": str(reopen), "reopen_sha256": reopen_sha,
        "observations": entries, "write_verification": "pending", "capture_authorized": False,
    }
    if journal:
        check_history()
        result["dispatch_journal"] = publish_event(
            "SequenceCompleted.json", "sequence_completed",
            decision=previous, dispatches=dispatches, status=result["status"],
            write_verification=result["write_verification"], capture_authorized=result["capture_authorized"],
        )
    return result
