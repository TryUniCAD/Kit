# SPDX-License-Identifier: MIT
import os
import sqlite3
import subprocess
import sys
import time
from contextlib import closing
from dataclasses import dataclass, replace
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
from types import MappingProxyType

from WriterAdmission import (
    AdmissionRefused,
    ExpectedDispatch,
    ORDER,
    initialize_ledger,
    make_admission,
)


# the subprocess can exercise the bridge contract with synthetic inputs only
@dataclass(frozen=True)
class Dispatch:
    role: str
    target: Path
    request: bytes
    decision: MappingProxyType


# smoke checks must stay active when python optimization is enabled
def require(condition, message):
    if not condition:
        raise AssertionError(message)


# all negative cases check that control never reaches the admitted body
def refused(admit, dispatch, reason):
    try:
        with admit(dispatch):
            raise AssertionError("refused dispatch reached the body")
    except AdmissionRefused as error:
        require(reason in str(error), f"expected refusal {reason!r}, received {error!s}")
    else:
        raise AssertionError("expected a refusal")


# each worker gets independently constructed expectations in its own output
def fixtures(output):
    output.mkdir()
    expected = {}
    for role in ORDER:
        target = output / f"{role}-synthetic"
        target.mkdir()
        decision_path = output / f"{role}-Decision.json"
        decision_bytes = (f"synthetic decision for {role}\n").encode()
        decision_path.write_bytes(decision_bytes)
        request_role = "ControlAfter" if role == "FinalControl" else role
        request = ('{"role":"' + request_role + '"}\n').encode()
        expected[role] = ExpectedDispatch(
            request,
            target,
            {
                "path": str(decision_path),
                "sha256": sha256(decision_bytes).hexdigest(),
                "bytes": len(decision_bytes),
            },
        )
    return expected


# an external observation of the database proves the commit precedes the yield
def ledger_rows(ledger):
    with closing(sqlite3.connect(ledger.as_uri() + "?mode=ro", uri=True)) as connection:
        return connection.execute(
            "SELECT plan_sha256, role, output, returned, request_sha256 FROM charges ORDER BY rowid"
        ).fetchall()


# short barrier polling makes competing processes start from the same boundary
def wait_for(path):
    deadline = time.monotonic() + 10
    while not path.exists():
        require(time.monotonic() < deadline, f"barrier timed out: {path.name}")
        time.sleep(0.01)


# the child never imports the observer and can die directly after the commit
def worker(ledger, output, plan, mode, barrier=None):
    plan_sha256 = sha256(plan.encode()).hexdigest()
    expected = fixtures(output)
    stop = mode == "stopped"

    # the mock owner exposes a stop signal independent of the dispatch
    def stop_requested():
        return stop

    # the mock owner can withdraw approval while checking freshness
    def check_freshness(digest, role):
        nonlocal stop
        require(digest == plan_sha256 and role in expected, "wrong freshness inputs")
        if mode == "stop-during-check":
            stop = True
        if mode == "callback-error":
            raise RuntimeError("synthetic freshness failure")
        return mode != "stale"

    inputs = dict(
        ledger_path=ledger,
        plan_sha256=plan_sha256,
        output=output,
        expected_for_role=expected.__getitem__,
        stop_requested=stop_requested,
        check_freshness=check_freshness,
    )
    if mode == "missing-ledger":
        try:
            make_admission(**inputs)
        except ValueError as error:
            require("existing common owner ledger" in str(error), f"wrong missing ledger refusal: {error!s}")
            require(not ledger.exists(), "admission created a replacement ledger")
            return
        raise AssertionError("admission accepted a missing ledger")
    admit = make_admission(**inputs)
    dispatches = {
        role: Dispatch(role, item.target, item.request, MappingProxyType(dict(item.decision)))
        for role, item in expected.items()
    }
    first = dispatches[ORDER[0]]
    second = dispatches[ORDER[1]]
    refusals = {
        "stopped": "stop is active",
        "stale": "stale",
        "stop-during-check": "stop changed",
        "duplicate": "duplicate attempt",
        "exhausted": "allowance exhausted",
    }
    if mode in refusals:
        refused(admit, first, refusals[mode])
        return
    if mode == "callback-error":
        try:
            with admit(first):
                raise AssertionError("callback failure reached the body")
        except RuntimeError as error:
            require(str(error) == "synthetic freshness failure", "unexpected callback failure")
        else:
            raise AssertionError("missing callback failure")
        return
    if mode == "bindings":
        refused(admit, second, "out of sequence")
        refused(admit, replace(first, request=first.request + b" "), "request differs")
        refused(admit, replace(first, target=second.target), "target differs")
        wrong_pin = MappingProxyType(dict(first.decision, sha256="5" * 64))
        refused(admit, replace(first, decision=wrong_pin), "decision differs")
        return
    if mode == "body-error":
        failure = RuntimeError("synthetic body failure")
        try:
            with admit(first):
                raise failure
        except RuntimeError as error:
            require(error is failure, "body failure was masked")
        refused(admit, first, "duplicate attempt")
        refused(admit, second, "interrupted role")
        return
    if barrier is not None:
        (barrier.parent / f"{output.name}.ready").touch()
        wait_for(barrier)
    try:
        phases = dispatches.values() if mode == "complete" else (first,)
        for dispatch in phases:
            with admit(dispatch) as authorized:
                require(authorized is dispatch, "bridge requires the original dispatch instance")
                row = (
                    plan_sha256, dispatch.role, str(output), 0, sha256(dispatch.request).hexdigest()
                )
                require(row in ledger_rows(ledger), "charge was not visible before yield")
                if mode == "crash":
                    os._exit(73)
    except AdmissionRefused as error:
        if mode not in {"race-plan", "race-allowance"}:
            raise
        reason = "duplicate attempt" if mode == "race-plan" else "allowance exhausted"
        require(reason in str(error), f"unexpected race refusal: {error!s}")
        print("refused")
    else:
        print("admitted")


# all admission cases run in a separate interpreter against the same ledger file
def child_command(ledger, output, plan, mode, barrier=None):
    entry = (
        "import sys; from pathlib import Path; from CheckWriterAdmission import worker; "
        "worker(Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3], sys.argv[4], *map(Path, sys.argv[5:]))"
    )
    command = [sys.executable, "-B", "-c", entry, str(ledger), str(output), plan, mode]
    if barrier is not None:
        command.append(str(barrier))
    return command


# unexpected error codes include the child traceback in the smoke failure
def run_child(ledger, output, plan, mode, *, code=0):
    result = subprocess.run(
        child_command(ledger, output, plan, mode),
        cwd=Path(__file__).resolve().parent,
        capture_output=True,
        text=True,
        timeout=15,
    )
    require(result.returncode == code, f"{mode} exited {result.returncode}\n{result.stdout}{result.stderr}")


# two independent interpreters must never both acquire the same claim or final slot
def race(root, allowance, mode, plans):
    root.mkdir()
    ledger = initialize_ledger(root / "Ledger.sqlite", allowance=allowance)
    barrier = root / "start"
    jobs = []
    try:
        for index, plan in enumerate(plans):
            command = child_command(ledger, root / f"output-{index}", plan, mode, barrier)
            jobs.append(
                subprocess.Popen(
                    command,
                    cwd=Path(__file__).resolve().parent,
                    stdout=subprocess.PIPE,
                    stderr=subprocess.PIPE,
                    text=True,
                )
            )
        for index in range(len(jobs)):
            wait_for(root / f"output-{index}.ready")
        barrier.touch()
        outcomes = []
        for job in jobs:
            stdout, stderr = job.communicate(timeout=15)
            require(job.returncode == 0, f"race worker failed\n{stdout}{stderr}")
            outcomes.append(stdout.strip())
        require(sorted(outcomes) == ["admitted", "refused"], f"wrong race outcomes: {outcomes!r}")
        rows = ledger_rows(ledger)
        require(len(rows) == 1 and rows[0][3] == 1, "race must leave exactly one returned charge")
    finally:
        for job in jobs:
            if job.poll() is None:
                job.kill()
                job.communicate()


# scenario groups use separate synthetic ledgers inside the private output directory
def smoke():
    with TemporaryDirectory(prefix="writer-admission-") as temp:
        root = Path(temp).resolve()
        run_child(root / "Missing.sqlite", root / "missing", "synthetic-plan", "missing-ledger")
        ledger = initialize_ledger(root / "Ledger.sqlite", allowance=6)
        for mode in ("bindings", "stopped", "stale", "stop-during-check", "callback-error"):
            run_child(ledger, root / mode, "validation-plan", mode)
            require(ledger_rows(ledger) == [], f"{mode} left a charge before yield")
        run_child(ledger, root / "complete", "validation-plan", "complete")
        rows = ledger_rows(ledger)
        require(
            [(row[1], row[3]) for row in rows] == [(role, 1) for role in ORDER],
            "wrong sequence charges",
        )
        require(rows[3][4] == rows[5][4], "repeated control request should charge each distinct role")
        run_child(ledger, root / "duplicate", "validation-plan", "duplicate")
        run_child(ledger, root / "exhausted", "different-plan", "exhausted")
        require(ledger_rows(ledger) == rows, "refusal changed the spent allowance")

        interrupted = initialize_ledger(root / "Interrupted.sqlite", allowance=2)
        run_child(interrupted, root / "crash", "crashed-plan", "crash", code=73)
        run_child(interrupted, root / "crash-retry", "crashed-plan", "duplicate")
        run_child(interrupted, root / "body-error", "failed-plan", "body-error")
        run_child(interrupted, root / "after-interruption", "another-plan", "exhausted")
        rows = ledger_rows(interrupted)
        require(
            [(row[1], row[3]) for row in rows] == [(ORDER[0], 0)] * 2,
            "interruption refunded a charge",
        )

        race(root / "race-plan", 6, "race-plan", ("shared-plan", "shared-plan"))
        race(root / "race-allowance", 1, "race-allowance", ("plan-a", "plan-b"))
    print("PASS: missing ledger, exact bindings, stop and freshness, six roles, races, and interrupted charges")


if __name__ == "__main__":
    require(len(sys.argv) == 1, "run without arguments for the synthetic smoke")
    smoke()
