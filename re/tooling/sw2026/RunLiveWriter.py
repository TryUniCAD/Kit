# SPDX-License-Identifier: MIT
"""Run the native observer only with a pinned, independently managed owner permit."""
import argparse
from contextlib import closing, contextmanager
from hashlib import sha256
import os
from pathlib import Path
import sqlite3
import sys
import time

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path[:0] = [str(HERE), str(ROOT / "src"), str(ROOT / "re/automation")]

from ObserveEncoderRoundTrip import run_phase
from PrepareWriterReopenInput import ReadBytes, canonical_json, read_pinned, read_record, sync_directory
from ReconcileWriterCharges import LEDGER_LIMIT, directory, no_sidecars, reconcile
from RunWriterOwnerSequence import run_owner_sequence
from WriterAdmission import AdmissionRefused, ORDER


def require(value, message):
    if not value:
        raise AdmissionRefused(message)


def absent(path):
    try:
        path.lstat()
    except FileNotFoundError:
        return True
    return False


def run(permit, pin):
    require(os.name == "nt", "the live writer observer requires Windows")
    directory(permit.parent)

    def authority():
        raw, _ = read_pinned(permit, pin, 65536, "owner permit")
        policy = read_record(raw)
        require(set(policy) == {"schema", "approved", "roles", "phase_inputs", "phase_sha256", "ledger",
                                "ledger_sha256", "output", "retained", "stop", "expires_unix"}
                and policy["schema"] == "kit.writer.live.v1" and policy["approved"] is True
                and policy["roles"] == list(ORDER) and type(policy["expires_unix"]) is int
                and time.time() < policy["expires_unix"], "missing, stale or incomplete owner authorization")
        return policy

    policy = authority()
    inputs, ledger, output, retained, stop = (Path(policy[k]) for k in ("phase_inputs", "ledger", "output", "retained", "stop"))
    directory(inputs)
    for path in (ledger, output, retained, stop):
        directory(path.parent)
        require(path.name and path.name not in (".", "..") and ":" not in path.name and path.name == path.name.rstrip(" .") and not path.is_reserved(), "invalid owner path")
    lock = ledger.with_name(ledger.name + ".sequence-lock")
    paths = (permit, inputs, ledger, output, retained, stop, lock)
    require(not any(a.is_relative_to(b) for a in paths for b in paths if a is not b), "owner paths overlap")
    plan = policy["phase_sha256"]

    def stopped():
        directory(stop.parent)
        return not absent(stop) or authority() != policy

    @contextmanager
    def ownership():
        lock.mkdir()
        try:
            require(absent(retained) and absent(output) and not stopped(), "existing result or stop requested")
            no_sidecars(ledger)
            raw, _ = read_pinned(ledger, policy["ledger_sha256"], LEDGER_LIMIT, "initial owner ledger")
            with closing(sqlite3.connect(":memory:")) as db:
                db.deserialize(raw)
                db.execute("PRAGMA trusted_schema = OFF")
                db.execute("PRAGMA query_only = ON")
                allowance, = db.execute("SELECT allowance FROM ledger WHERE singleton=1 AND version=1").fetchone()
                used, pending = db.execute("SELECT COUNT(*), COUNT(*) FILTER (WHERE returned != 1) FROM charges").fetchone()
                require(not pending and allowance - used >= len(ORDER), "pending charges or insufficient allowance")
            read_pinned(ledger, policy["ledger_sha256"], LEDGER_LIMIT, "initial owner ledger")
            yield True
        finally:
            lock.rmdir()

    def approve(current, role):
        return current == plan and role in ORDER and not stopped()

    def observe(*args, **kwargs):
        require(not stopped(), "owner stopped before native launch")
        return run_phase(*args, **kwargs)

    def retain(current, terminal):
        require(current == plan, "terminal plan differs")
        ledger_pin = sha256(ReadBytes(ledger, LEDGER_LIMIT)).hexdigest()
        proof = reconcile(output, ledger, plan, ledger_pin, terminal["sha256"], inputs / "PhaseInputs.json")
        raw = canonical_json(dict(permit_sha256=pin, plan_sha256=plan, terminal=dict(terminal), reconciliation=proof))
        directory(retained.parent)
        with retained.open("xb") as stream:
            stream.write(raw)
            stream.flush()
            os.fsync(stream.fileno())
        sync_directory(retained.parent)
        return ReadBytes(retained, len(raw)) == raw

    return run_owner_sequence(root=ROOT, phase_inputs=inputs, phase_sha256=plan, ledger_path=ledger,
                              output=output, approve=approve, stop_requested=stopped, ownership=ownership(),
                              observe=observe, retain_terminal=retain)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--permit", type=Path, required=True)
    parser.add_argument("--permit-sha256", required=True)
    args = parser.parse_args()
    print(run(args.permit, args.permit_sha256)["status"])
