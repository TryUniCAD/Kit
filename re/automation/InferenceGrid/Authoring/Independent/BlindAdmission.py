# SPDX-License-Identifier: MIT
"""Reserve the owner-pinned exposure ledger while admitting an independently verified report."""

from contextlib import closing, contextmanager
from contextvars import ContextVar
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
def sealed_report(args, *, hold_writers=False):
    path = args.exposure_store
    require(path.is_absolute() and path.resolve(strict=True) == path and path.is_file(),
            "use an existing absolute, direct exposure database")
    report = load(pinned_bytes(args.report.resolve(strict=True), args.report_sha256, ROOT))
    mode = "rw" if hold_writers else "ro"
    with closing(sqlite3.connect(path.as_uri() + "?mode=" + mode, uri=True,
                                 timeout=0, isolation_level=None)) as db:
        try:
            db.execute("BEGIN IMMEDIATE" if hold_writers else "BEGIN")
            db.execute("PRAGMA query_only=ON")
            CheckQualification(db, report, args.slot)
            check_owners(db, report, args.slot)
        except sqlite3.OperationalError as error:
            if (getattr(error, "sqlite_errorcode", 0) & 255) in (sqlite3.SQLITE_BUSY, sqlite3.SQLITE_LOCKED):
                raise ExposureBusy("exposure ledger is busy") from error
            raise
        yield report


def check_report(args):
    with sealed_report(args) as report:
        return report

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
