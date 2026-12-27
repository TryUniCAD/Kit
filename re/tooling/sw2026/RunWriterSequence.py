# SPDX-License-Identifier: MIT
"""Run one offline writer sequence using an explicitly supplied execution adapter."""

from datetime import datetime, timezone
from pathlib import Path
from tempfile import mkdtemp
from types import SimpleNamespace

from PrepareWriterReopenInput import EXPECTATION_LIMIT, check_directories, prepare_reopen, read_pinned
from SelectWriterPhase import ORDER, sequence
from VerifyWriterWorkerCustody import timestamp
from PrepareWriterReopenInput import ReadBytes, read_record, digest as sha256_bytes


def run_sequence(phase_inputs, phase_sha256, output, execute):
    """Run a fresh sequence; execute returns a record path and independent digest."""
    phase_inputs = Path(phase_inputs).resolve(strict=True)
    output = Path(output).absolute()
    if output.exists() or output.is_symlink():
        raise FileExistsError("sequence output already exists; interrupted history cannot resume")
    check_directories(output)
    output.mkdir()
    history = []
    worker_files = []

    def check_history():
        for path, digest in worker_files:
            read_pinned(path, digest, EXPECTATION_LIMIT, "worker custody")
        for pin in history:
            _, current = read_pinned(Path(pin["path"]), pin["sha256"], EXPECTATION_LIMIT, "retained decision")
            if current != pin:
                raise ValueError("retained decision changed")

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
        started = timestamp(datetime.now(timezone.utc).isoformat())
        record, digest = execute(role, decision["request"], target)
        ended = timestamp(datetime.now(timezone.utc).isoformat())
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
    if decision.get("status") != "observations_complete_pending_owner_review":
        raise ValueError("sequence did not finish in pending owner review")
    return {
        "decision": previous, "history": history, "status": decision["status"],
        "reopen_input": str(reopen), "reopen_sha256": reopen_sha,
        "observations": entries, "write_verification": "pending", "capture_authorized": False,
    }
