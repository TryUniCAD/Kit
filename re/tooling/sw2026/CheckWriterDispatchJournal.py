# SPDX-License-Identifier: MIT
import json
import os
import subprocess
import sys
from datetime import datetime, timedelta, timezone
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
from time import sleep


if not __debug__:
    raise RuntimeError("run the smoke without Python optimization")

base = Path(__file__).resolve().parent
root = base.parents[2]
sys.path[:0] = [str(root / name) for name in ("re/tooling/sw2026", "re/automation", "src")]
child_mode = "--interrupt-child"
permitted_command = None


def offline(event, args):
    if event == "subprocess.Popen" and args[1] == permitted_command:
        return
    if event in {"subprocess.Popen", "os.system", "os.exec", "os.startfile"} or event.startswith("socket."):
        raise RuntimeError(f"offline smoke refused {event}")
    if event == "import" and args[0].startswith(("pythoncom", "win32com")):
        raise RuntimeError(f"offline smoke refused COM import {args[0]}")


sys.addaudithook(offline)

import PrepareWriterMeasurementRequest as measurement
import PrepareWriterPhaseInputs as phase_inputs
from PrepareWriterReopenInput import canonical_json
from RunWriterSequence import run_sequence
from SelectWriterPhase import ORDER
from VerifyWriterDispatchJournal import verify_dispatch_journal
from VerifyWriterWorkerCustody import timestamp


def content_pin(raw):
    return {"sha256": sha256(raw).hexdigest(), "bytes": len(raw)}


def file_pin(path):
    return {"path": str(path), **content_pin(path.read_bytes())}


def read_pin(pin):
    path = Path(pin["path"])
    assert file_pin(path) == pin, path
    return json.loads(path.read_bytes())


def write(path, value):
    raw = value if isinstance(value, bytes) else canonical_json(value)
    path.write_bytes(raw)
    return content_pin(raw)["sha256"]


def synthetic_candidate(neutral, expected, locator, written_at):
    marker = b"synthetic candidate marker"
    return marker, {"stage": "awaiting_native_measurement", "fixture": content_pin(neutral)}


measurement.candidate_evidence = synthetic_candidate
phase_inputs.candidate_evidence = synthetic_candidate


def make_inputs(case):
    control = case / "Control.SLDPRT"
    edited = case / "EditedControl.SLDPRT"
    expectations = case / "Expectations.json"
    expected_hash = write(expectations, {
        "control": {"native_locator": str(control), "sha256": write(control, b"control marker")},
        "edited_control": {"native_locator": str(edited), "sha256": write(edited, b"edited control marker")},
        "initial_depth_mm": 4,
        "edit": {"dimension": "depth", "value_mm": 8},
    })
    neutral = case / "Neutral.json"
    write(neutral, {"fixture": "synthetic marker inputs"})
    executable = case / "NeverRun.exe"
    executable_hash = write(executable, b"non-executable marker")
    bundle = case / "Bundle"
    request = measurement.prepare_request(
        neutral, expectations, str(case / "Unpublished.SLDPRT"), 1767225600, bundle,
    )
    phases = case / "Inputs"
    pin = phase_inputs.prepare_phases(
        bundle, request["sha256"], expectations, expected_hash, executable, executable_hash, phases,
    )
    return phases, pin["sha256"]


def adapter(role, request, target):
    started = datetime.now(timezone.utc)
    sleep(0.002)
    ended = datetime.now(timezone.utc)
    assert ended - started >= timedelta(microseconds=1)
    native_start = f"windows:{timestamp(started.isoformat())}"
    pid = 300 + ORDER.index(role)
    record = {
        "role": request["role"], "passed": True, "source_sha256": request["source_sha256"],
        "open_errors": 0, "open_warnings": 0,
        "states": {"Initial": {"fixture": True}, "Rebuilt": {"fixture": True}},
        "oracle_identity": {
            "pid": pid, "started": native_start, "sha256": request["executable_sha256"],
            "build": "synthetic", "revision": "synthetic",
        },
        "exit": {"observation": "windows_process_exit_handle", "pid": pid, "started": native_start,
                 "exit_code": 0, "exit_filetime": timestamp(ended.isoformat())},
    }
    if role == "CandidateGenerated":
        record["states"]["Edited"] = {"depth_m": request["edit_depth_m"]}
        record["save_status"] = {"saved": True, "errors": 0, "warnings": 0}
        record["derivative_sha256"] = write(target / "Edited.SLDPRT", b"synthetic derivative marker")
    record_path = target / "Record.json"
    record_hash = write(record_path, record)
    request_hash = write(target / "Request.json", json.dumps(request).encode())
    log_hash = write(target / "Worker.log", b"" if role == "FinalControl" else b"synthetic log")
    write(target / "Custody.json", {
        "schema": "kit.sw2026.encoder-worker-custody.v1",
        "role": request["role"], "worker_pid": pid + 100,
        "worker_started_utc": started.isoformat(), "worker_ended_utc": ended.isoformat(),
        "worker_exit_code": 0, "timed_out": False, "request_sha256": request_hash,
        "record_sha256": record_hash, "worker_log_sha256": log_hash,
    })
    return record_path, record_hash


def inspect_start(role, request, target):
    ordinal = ORDER.index(role) + 1
    folder = target.parent / "DispatchJournal"
    start = json.loads((folder / f"{ordinal:02d}-Started.json").read_bytes())
    assert start["event"] == "dispatch_started" and start["ordinal"] == ordinal and start["role"] == role
    assert start["schema"] == "kit.sw2026.writer-dispatch-journal.v1"
    assert start["target"] == str(target) and start["request"] == content_pin(canonical_json(request))
    assert read_pin(start["decision"])["decision"]["request"] == request
    assert timestamp(start["started_utc"]) <= timestamp(datetime.now(timezone.utc).isoformat())
    assert len(list(folder.glob("*-Completed.json"))) == ordinal - 1
    assert not (folder / "SequenceCompleted.json").exists()


def checked_adapter(role, request, target):
    inspect_start(role, request, target)
    return adapter(role, request, target)


def interrupt_adapter(role, request, target):
    result = checked_adapter(role, request, target)
    if role == "EditControl":
        os._exit(47)
    return result


def verify_complete(output, result):
    folder = output / "DispatchJournal"
    manifest = read_pin(result["dispatch_journal"])
    assert Path(result["dispatch_journal"]["path"]) == folder / "SequenceCompleted.json"
    assert manifest["event"] == "sequence_completed"
    assert manifest["decision"] == result["decision"]
    assert manifest["status"] == "observations_complete_pending_owner_review"
    assert manifest["write_verification"] == "pending" and manifest["capture_authorized"] is False
    assert len(list(folder.iterdir())) == 13
    for ordinal, (role, pin) in enumerate(zip(ORDER, manifest["dispatches"], strict=True), 1):
        assert Path(pin["path"]) == folder / f"{ordinal:02d}-Completed.json"
        completed = read_pin(pin)
        assert completed["event"] == "dispatch_completed" and completed["ordinal"] == ordinal
        assert completed["role"] == role and completed["attempt_id"] == manifest["attempt_id"]
        assert Path(completed["start"]["path"]) == folder / f"{ordinal:02d}-Started.json"
        started = read_pin(completed["start"])
        assert started["attempt_id"] == manifest["attempt_id"]
        accepted = read_pin(completed["accepting_decision"])
        row = accepted["observations"][-1]
        assert accepted["previous"] == started["decision"]
        assert row["role"] == role and row["record"] == completed["record"] and row["custody"] == completed["custody"]
        record = read_pin(completed["record"])
        assert record["role"] == ("ControlAfter" if role == "FinalControl" else role)
        custody = read_pin(completed["custody"])
        assert file_pin(Path(completed["log"]["path"])) == completed["log"]
        assert completed["log"]["sha256"] == custody["worker_log_sha256"]
        assert (timestamp(started["started_utc"]) <= timestamp(custody["worker_started_utc"])
                < timestamp(custody["worker_ended_utc"]) <= timestamp(completed["completed_utc"]))
    return manifest["attempt_id"]


def wrong_digest(role, request, target):
    record, _ = checked_adapter(role, request, target)
    return record, "0" * 64


def broken_log(role, request, target):
    result = checked_adapter(role, request, target)
    write(target / "Worker.log", b"modified synthetic log")
    return result


def mutate_start(role, request, target):
    result = checked_adapter(role, request, target)
    write(target.parent / "DispatchJournal" / "01-Started.json", {})
    return result


def smoke(case):
    global permitted_command
    phases, phase_hash = make_inputs(case)
    default_output = case / "Default"
    default = run_sequence(phases, phase_hash, default_output, adapter)
    assert "dispatch_journal" not in default and not (default_output / "DispatchJournal").exists()
    assert tuple(row[0] for row in default["observations"]) == ORDER
    assert default["write_verification"] == "pending" and default["capture_authorized"] is False
    print("default path passed all six selector phases without a journal", flush=True)

    interrupted_output = case / "Interrupted"
    interrupted = interrupted_output / "DispatchJournal"
    interrupted_command = [sys.executable, "-B", str(Path(__file__).resolve()), child_mode,
                           str(phases), phase_hash, str(interrupted_output)]
    permitted_command = subprocess.list2cmdline(interrupted_command)
    try:
        child = subprocess.run(interrupted_command, timeout=30)
    finally:
        permitted_command = None
    assert child.returncode == 47, child.returncode
    assert sorted(p.name for p in interrupted.iterdir()) == ["01-Completed.json", "01-Started.json", "02-Started.json"]
    partial_start = json.loads((interrupted / "02-Started.json").read_bytes())
    assert (Path(partial_start["target"]) / "Record.json").is_file()
    try:
        run_sequence(phases, phase_hash, interrupted_output, checked_adapter, journal=True)
    except FileExistsError:
        pass
    else:
        raise AssertionError("interrupted output reused")
    print("hard exit preserved one completed dispatch and one unmatched start, even with partial worker output", flush=True)

    for callback, reason in ((wrong_digest, "observation"), (broken_log, "worker custody files"),
                             (mutate_start, "dispatch journal")):
        output = case / callback.__name__
        try:
            run_sequence(phases, phase_hash, output, callback, journal=True)
        except ValueError as error:
            assert reason in str(error), error
        else:
            raise AssertionError(f"{callback.__name__} accepted")
        assert [p.name for p in (output / "DispatchJournal").iterdir()] == ["01-Started.json"]
    print("wrong record digest, altered log and altered start refused completion", flush=True)

    for change_at in (2, 6):
        prior = []
        def change_prior_log(role, request, target):
            result = checked_adapter(role, request, target)
            prior.append(target / "Worker.log")
            if len(prior) == change_at:
                prior[0].write_bytes(b"later callback replaced the log")
            return result
        output = case / f"ChangedAt{change_at}"
        try:
            run_sequence(phases, phase_hash, output, change_prior_log, journal=True)
        except ValueError as error:
            assert "worker log" in str(error), error
        else:
            raise AssertionError("changed earlier log accepted")
        assert len(prior) == change_at
        assert not (output / "DispatchJournal" / "SequenceCompleted.json").exists()
    print("earlier worker log replacement at dispatch two and six refused completion", flush=True)

    fresh_output = case / "Fresh"
    result = run_sequence(phases, phase_hash, fresh_output, checked_adapter, journal=True)
    attempt_id = verify_complete(fresh_output, result)
    assert attempt_id != partial_start["attempt_id"]
    terminal = result["dispatch_journal"]
    def verify():
        return verify_dispatch_journal(
            Path(terminal["path"]), terminal["sha256"],
            root_sha256=result["history"][0]["sha256"], final_sha256=result["decision"]["sha256"],
        )
    proof = verify()
    assert proof["attempt_id"] == attempt_id and proof["capture_authorized"] is False
    assert proof["write_verification"] == "pending" and proof["status"] == "dispatch_journal_verified"
    first_event = fresh_output / "DispatchJournal" / "01-Started.json"
    original = first_event.read_bytes()
    first_event.write_bytes(original + b" ")
    try:
        verify()
    except ValueError:
        pass
    else:
        raise AssertionError("altered dispatch journal passed replay")
    first_event.write_bytes(original)
    assert verify() == proof
    print("fresh attempt passed all six selector phases, verified 13 journal entries and stayed pending owner review")


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == child_mode:
        phases, phase_hash, output = sys.argv[2:]
        run_sequence(phases, phase_hash, output, interrupt_adapter, journal=True)
        raise AssertionError("interrupt adapter returned")
    with TemporaryDirectory(prefix="WriterDispatchJournal-") as temp:
        smoke(Path(temp).resolve())
