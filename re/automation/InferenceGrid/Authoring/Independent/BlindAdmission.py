# SPDX-License-Identifier: MIT
"""Reserve the owner-pinned exposure ledger while admitting an independently verified report."""

from contextlib import closing, contextmanager
from contextvars import ContextVar
import os
from pathlib import Path
import sqlite3
import sys

from RuleContract import load, pinned_bytes, require

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]
sys.path[:0] = [str(HERE.parent), str(HERE.parents[2])]

from Records import digest
from VerifyRules import CheckQualification

EXPOSURE_BUSY = 75
DIRECTION_ATTESTATION = "private-direction-attestation-v1"
_direction_writer = ContextVar("direction_writer", default=None)


def direction_writer(path):
    reservation = _direction_writer.get()
    if reservation is None:
        return None
    reserved_path, stamp, db = reservation
    require(reserved_path == path and os.path.samestat(path.stat(), stamp) and db.in_transaction,
            "private direction ledger changed during admission")
    return db


class ExposureBusy(ValueError):
    """The owner can retry after the current exposure writer finishes."""


def check_owners(db, report, slot):
    proof = report["qualified"][slot]
    for case in proof["evidence"]:
        owner = digest(dict(baseline=report["baseline"], slot=slot, source=case["source"]))
        source_token = "source:" + digest(case["source"])
        tokens = {case["case"], source_token}
        tokens.update("checkpoint:" + sample["checkpoint"] for sample in case["files"])
        tokens.update("archive:" + sample["source"] for sample in case["files"])
        require(all(db.execute("SELECT owner FROM exposure WHERE worker=? AND token=?",
                               (proof["worker"], token)).fetchone() == (owner,) for token in tokens),
                "validation evidence was subsequently exposed")


@contextmanager
def report_reservation(args, *, hold_writers=False):
    report = load(pinned_bytes(args.report.resolve(strict=True), args.report_sha256, ROOT))
    require(isinstance(report, dict), "expected a verifier report object")
    direction = report.get("kind") == DIRECTION_ATTESTATION
    path = args.exposure_store
    require(path.is_absolute() and path.resolve(strict=True) == path and path.is_file(),
            "use an existing absolute, direct exposure database")
    if direction:
        try:
            from DirectionPreflight import owner_inputs
            require(owner_inputs(report)[2] == path, "the owner ledger differs from the reserved ledger")
        except Exception:
            raise ValueError("private direction evidence held") from None
        if not hold_writers:
            yield report
            return
        from GapExposure import _check_sidecars
        stamp = path.stat()
        with path.open("rb") as stream:
            header = stream.read(20)
        require(len(header) == 20 and header[:16] == b"SQLite format 3\x00", "invalid private direction ledger")
        _check_sidecars(path, header[18] == 2)
    mode = "rw" if hold_writers else "ro"
    with closing(sqlite3.connect(path.as_uri() + "?mode=" + mode, uri=True,
                                 timeout=0, isolation_level=None)) as db:
        try:
            db.execute("BEGIN IMMEDIATE" if hold_writers else "BEGIN")
            db.execute("PRAGMA query_only=ON")
            if not direction:
                CheckQualification(db, report, args.slot)
                check_owners(db, report, args.slot)
        except sqlite3.OperationalError as error:
            if (getattr(error, "sqlite_errorcode", 0) & 255) in (sqlite3.SQLITE_BUSY, sqlite3.SQLITE_LOCKED):
                raise ExposureBusy("exposure ledger is busy") from error
            raise
        if direction:
            token = _direction_writer.set((path, stamp, db))
            try:
                direction_writer(path)
                yield report
            finally:
                _direction_writer.reset(token)
        else:
            yield report


def verify_direction(args, rule, report):
    try:
        from DirectionPreflight import preflight
        return preflight(args, rule, report)
    except Exception:
        raise ValueError("private direction evidence held") from None

_active = ContextVar("active_validation", default=None)


@contextmanager
def authorized(identity, binding, admission):
    token = _active.set((identity, binding, admission))
    try:
        yield
    finally:
        _active.reset(token)


def current(identity, binding):
    value = _active.get()
    require(value is not None and value[:2] == (identity, binding), "missing sealed verifier admission")
    return value[2]
