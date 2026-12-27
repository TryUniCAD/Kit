# SPDX-License-Identifier: MIT
from contextlib import closing, contextmanager
from dataclasses import replace
from datetime import datetime, timezone
from hashlib import sha256
import json
import os
from pathlib import Path
import sqlite3
import subprocess
import sys
from tempfile import TemporaryDirectory
from time import sleep
from types import SimpleNamespace


# the exercise keeps all marker files below the private tool directory
HERE = Path(__file__).resolve().parent


# the synthetic record uses the same timestamp epoch as the custody verifier
WINDOWS_EPOCH = datetime(1601, 1, 1, tzinfo=timezone.utc)


# the fake worker needs a process lifetime that the real selector can check
def filetime():
    elapsed = datetime.now(timezone.utc) - WINDOWS_EPOCH
    return (elapsed.days * 86400 + elapsed.seconds) * 10000000 + elapsed.microseconds * 10


# only the synthetic child branch may write fake observer evidence
def synthetic_worker(request_path, response_path):

    # child instructions have no authority to open a service or launch another process
    def offline(event, args):
        if (
            event in {"subprocess.Popen", "os.system", "os.exec", "os.startfile"}
            or event.startswith("socket.")
            or event == "import" and args[0].startswith(("pythoncom", "win32com"))
        ):
            raise RuntimeError(f"synthetic worker refused {event}")

    sys.addaudithook(offline)
    target = request_path.parent
    assert target.is_relative_to(HERE)
    assert request_path == target / "Request.json" and response_path == target / "Record.json"
    request = json.loads(request_path.read_bytes())
    executable = Path(request["executable"])
    assert executable.name == "NeverRun.exe" and executable.is_relative_to(HERE)
    source = Path(request["source"])
    assert source.is_relative_to(HERE) and sha256(source.read_bytes()).hexdigest() == request["source_sha256"]
    pid = os.getpid()
    started = f"windows:{filetime()}"
    sleep(0.005)
    record = {
        "role": request["role"], "passed": True, "source_sha256": request["source_sha256"],
        "open_errors": 0, "open_warnings": 0,
        "states": {"Initial": {"fixture": True}, "Rebuilt": {"fixture": True}},
        "oracle_identity": {
            "pid": pid, "started": started, "sha256": request["executable_sha256"],
            "build": "synthetic", "revision": "synthetic",
        },
        "exit": {
            "observation": "windows_process_exit_handle", "pid": pid, "started": started,
            "exit_code": 0, "exit_filetime": filetime(),
        },
    }
    if request["role"] == "CandidateGenerated":
        derivative = b"synthetic edited derivative produced by the child"
        (target / "Edited.SLDPRT").write_bytes(derivative)
        record["save_status"] = {"saved": True, "errors": 0, "warnings": 0}
        record["derivative_sha256"] = sha256(derivative).hexdigest()
        record["states"]["Edited"] = {"depth_m": request["edit_depth_m"]}
    response_path.write_text(json.dumps(record), encoding="utf-8")
    print(f"synthetic observer {request['role']}")


# persisted rows verify that admission commits before the bridge can launch a worker
def ledger_rows(ledger):
    with closing(sqlite3.connect(ledger.as_uri() + "?mode=ro", uri=True)) as connection:
        return connection.execute(
            """SELECT ordinal, role, target, request_sha256, decision_path, decision_sha256, returned
                 FROM charges ORDER BY ordinal"""
        ).fetchall()


# the smoke uses the pinned bridge and selector with only the native process boundary replaced
def exercise(root, scratch):
    sys.path[:0] = [str(root / name) for name in ("re/tooling/sw2026", "re/automation", "re", "src")]
    import CheckWriterDispatchJournal as fixture
    import ObserveEncoderRoundTrip as observer
    import RunWriterParentBridge as bridge
    import SelectWriterPhase as selector
    import WriterAdmission as accounting
    from OwnerExpectations import bind_expectations

    for module in (fixture, observer, bridge, selector, accounting):
        assert Path(module.__file__).resolve().parent == root / "re" / "tooling" / "sw2026"
    launches = []
    active = None

    # only a committed charge for the exact active dispatch can start the fake process
    def launch(expected, *, stdout, stderr):
        ledger, dispatch = active
        assert expected == [
            sys.executable, "-B", str(Path(observer.__file__).resolve()), "--root", str(root),
            "phase", str(dispatch.target / "Request.json"), str(dispatch.target / "Record.json"),
        ]
        request = json.loads(Path(expected[-2]).read_bytes())
        assert fixture.canonical_json(request) == dispatch.request
        assert ledger_rows(ledger)[-1] == (
            selector.ORDER.index(dispatch.role) + 1, dispatch.role, str(dispatch.target),
            sha256(dispatch.request).hexdigest(), dispatch.decision["path"], dispatch.decision["sha256"], 0,
        )
        command = [sys.executable, "-B", str(Path(__file__).resolve()), "--synthetic-worker", *expected[-2:]]
        fixture.permitted_command = subprocess.list2cmdline(command)
        try:
            process = subprocess.Popen(command, stdout=stdout, stderr=stderr)
        finally:
            fixture.permitted_command = None
        launches.append((dispatch.role, request, process.pid))
        return process

    observer.subprocess = SimpleNamespace(
        Popen=launch, STDOUT=subprocess.STDOUT, TimeoutExpired=subprocess.TimeoutExpired
    )

    # each failure gets a fresh ledger so only roles admitted by that case can appear
    def run(label, *, trigger="ControlBefore", tamper=None, refusal=None, before_freshness=None, stale=False):
        case = scratch / label
        case.mkdir()
        phases, phase_hash = fixture.make_inputs(case)
        output = case / "Output"
        ledger = accounting.initialize_ledger(case / "Owner.sqlite", allowance=6)
        owner = bind_expectations(phase_inputs=phases, phase_sha256=phase_hash, output=output)
        count = len(launches)

        # the caller supplies the decision to continue even in a wholly synthetic exercise
        def stop_requested():
            return False

        # inject a mutation inside the ledger transaction to verify the second replay
        def check_freshness(plan, role):
            if before_freshness is not None and role == trigger:
                before_freshness(output, phases)
            return owner.check_freshness(plan, role)

        admit = accounting.make_admission(
            ledger_path=ledger, plan_sha256="0" * 64 if stale else owner.phase_sha256, output=owner.output,
            expected_for_role=owner.expected_for_role,
            stop_requested=stop_requested, check_freshness=check_freshness,
        )

        # a wrapper exposes the real dispatch to the process assertion and failure injections
        @contextmanager
        def exercise_admission(dispatch):
            nonlocal active
            supplied = dispatch
            if tamper is not None and dispatch.role == trigger:
                supplied = tamper(dispatch, output, phases)
            with admit(supplied) as authorized:
                assert authorized is dispatch
                assert active is None
                active = ledger, authorized
                try:
                    yield authorized
                    ordinal = selector.ORDER.index(dispatch.role) + 1
                    assert (output / "DispatchJournal" / f"{ordinal:02d}-Completed.json").is_file()
                finally:
                    active = None

        try:
            result = bridge.run_parent_sequence(
                owner.phase_inputs, owner.phase_sha256, owner.output, root=root, admit=exercise_admission,
            )
        except accounting.AdmissionRefused as error:
            assert refusal is not None and refusal in str(error), error
            earlier = selector.ORDER[:selector.ORDER.index(trigger)]
            assert [entry[0] for entry in launches[count:]] == list(earlier)
            assert [(row[1], row[-1]) for row in ledger_rows(ledger)] == [(role, 1) for role in earlier]
            assert not (output / "DispatchJournal" / "SequenceCompleted.json").exists()
            print(f"{label}: refused before charge and launch for {trigger}", flush=True)
            return
        assert refusal is None, label
        fixture.verify_complete(output, result)
        assert result["write_verification"] == "pending" and result["capture_authorized"] is False
        assert [(row[1], row[-1]) for row in ledger_rows(ledger)] == [(role, 1) for role in selector.ORDER]
        accepted = launches[count:]
        assert [row[0] for row in accepted] == list(selector.ORDER) and len({row[2] for row in accepted}) == 6
        assert accepted[3][1] == accepted[5][1] and accepted[5][1]["role"] == "ControlAfter"
        generated = Path(result["observations"][2][1])
        derivative = generated.with_name("Edited.SLDPRT")
        assert accepted[4][1]["source"] == str(derivative)
        assert accepted[4][1]["source_sha256"] == sha256(derivative.read_bytes()).hexdigest()
        assert accepted[4][1]["edit_depth_m"] is None
        assert len(result["history"]) == 8
        print("success: six subprocesses, six returned charges, dynamic reopen and final control", flush=True)
        print("success: eight selector decisions and thirteen journal records, owner review pending", flush=True)

        try:
            bind_expectations(phase_inputs=phases, phase_sha256=phase_hash, output=output)
        except FileExistsError:
            print("reused output: refused at binding", flush=True)
        else:
            raise AssertionError("existing output was authorized")

        fresh = case / "Unused"
        try:
            bind_expectations(phase_inputs=phases, phase_sha256="0" * 64, output=fresh)
        except ValueError as error:
            assert "phase custody" in str(error), error
            assert not fresh.exists()
            print("wrong digest: refused at binding", flush=True)
        else:
            raise AssertionError("unmatched phase digest was authorized")

    # a directory with the same role prefix must make selection ambiguous
    def compete(dispatch, output, phases):
        (output / f"{dispatch.role}-competing").mkdir()
        return dispatch

    # the current decision cannot stand in for the missing root of its history
    def omit_history(dispatch, output, phases):
        (output / "Decision00" / "Decision.json").unlink()
        return dispatch

    # a valid json document with a new hash still has to match the selector replay
    def rewrite_decision(dispatch, output, phases):
        path = output / "Decision00" / "Decision.json"
        payload = json.loads(path.read_bytes())
        payload["decision"]["write_verification"] = "passed"
        path.write_bytes(fixture.canonical_json(payload))
        return dispatch

    # changing the phase custody bytes must invalidate the owner's frozen digest
    def change_plan(output, phases):
        path = phases / "PhaseInputs.json"
        path.write_bytes(path.read_bytes() + b" ")

    # the proposed request must be identical to the selector's canonical bytes
    def change_request(dispatch, output, phases):
        return replace(dispatch, request=dispatch.request + b" ")

    # a real directory outside the authorized output must not become the current target
    def redirect_target(dispatch, output, phases):
        target = output.with_name(dispatch.target.name)
        target.mkdir()
        return replace(dispatch, target=target)

    # identical control request bytes cannot authorize a different phase's decision pin
    def reuse_control_decision(dispatch, output, phases):
        return replace(dispatch, decision=fixture.file_pin(output / "Decision03" / "Decision.json"))

    # independently computed request bytes must reject a handoff changed after selection
    def change_reopen(dispatch, output, phases):
        path = output / "ReopenInput" / "CandidateReopen.json"
        request = json.loads(path.read_bytes())
        request["edit_depth_m"] = 0.125
        path.write_bytes(fixture.canonical_json(request))
        return dispatch

    run("Success")
    run("CompetingTarget", tamper=compete, refusal="expected one ControlBefore target")
    run("ChangedRequest", tamper=change_request, refusal="dispatch request differs")
    run("RedirectedTarget", tamper=redirect_target, refusal="dispatch target differs")
    run("StalePlan", stale=True, refusal="owner evidence is stale")
    run(
        "MissingHistory", trigger="EditControl", tamper=omit_history,
        refusal="Decision.json",
    )
    run(
        "RewrittenHistory", trigger="EditControl", tamper=rewrite_decision,
        refusal="decision history differs at Decision00",
    )
    run(
        "ChangedPlan", before_freshness=change_plan,
        refusal="phase custody is empty or differs from its SHA-256 pin",
    )
    run(
        "ChangedReopen", trigger="CandidateReopen", tamper=change_reopen,
        refusal="CandidateReopen.json",
    )
    run(
        "StaleFinalControl", trigger="FinalControl", tamper=reuse_control_decision,
        refusal="dispatch decision differs",
    )
    print("PASS: synthetic process exercise", flush=True)


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("run the exercise without Python optimization")
    if len(sys.argv) == 4 and sys.argv[1] == "--synthetic-worker":
        synthetic_worker(Path(sys.argv[2]), Path(sys.argv[3]))
    elif len(sys.argv) == 2:
        with TemporaryDirectory(dir=HERE, prefix="Synthetic-") as directory:
            exercise(Path(sys.argv[1]).resolve(strict=True), Path(directory).resolve())
    else:
        raise SystemExit("usage: python -B CheckWriterExpectations.py PINNED_KIT_ROOT")
