# SPDX-License-Identifier: MIT
import os
import re
import sqlite3
from collections.abc import Mapping
from contextlib import contextmanager
from dataclasses import dataclass
from hashlib import sha256
from pathlib import Path
from uuid import uuid4


# the bridge distinguishes the final control even when its request repeats
ORDER = (
    "ControlBefore",
    "EditControl",
    "CandidateGenerated",
    "ControlAfter",
    "CandidateReopen",
    "FinalControl",
)


# callers need a single exception for refused or unrecordable admissions
class AdmissionRefused(PermissionError):
    pass


# trusted expectations can be prepared independently of the object being admitted
@dataclass(frozen=True)
class ExpectedDispatch:
    request: bytes
    target: Path
    decision: Mapping[str, str | int]


# the owner and bridge use the same literal form for content pins
def _is_digest(value):
    return type(value) is str and re.fullmatch(r"[0-9a-f]{64}", value) is not None


# a working directory change must never redirect accounting to another database
def _absolute_path(value):
    path = Path(value)
    if not path.is_absolute():
        raise ValueError("an absolute path is required")
    return path.resolve()


# an admission must fail closed if the owner ledger cannot safely commit
@contextmanager
def _transaction(path):
    try:
        connection = sqlite3.connect(path.as_uri() + "?mode=rw", uri=True, timeout=5)
        try:
            if connection.execute("PRAGMA journal_mode").fetchone() != ("delete",):
                raise AdmissionRefused("ledger must use delete journaling")
            connection.execute("PRAGMA synchronous=EXTRA")
            connection.execute("BEGIN IMMEDIATE")
            yield connection
            connection.commit()
        finally:
            connection.close()
    except sqlite3.Error as error:
        raise AdmissionRefused("ledger transaction failed") from error


# provisioning is explicit so a missing ledger cannot reset a spent allowance
def initialize_ledger(path, *, allowance):
    if type(allowance) is not int or not 1 <= allowance <= 2**63 - 1:
        raise ValueError("allowance must be a positive SQLite integer")
    if Path(path).is_symlink():
        raise FileExistsError(path)
    path = _absolute_path(path)
    os.close(os.open(path, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600))
    with _transaction(path) as connection:
        connection.execute("""
            CREATE TABLE ledger (
                singleton INTEGER PRIMARY KEY CHECK (singleton = 1),
                version INTEGER NOT NULL CHECK (version = 1),
                allowance INTEGER NOT NULL CHECK (allowance > 0)
            )
            """)
        connection.execute("INSERT INTO ledger VALUES (1, 1, ?)", (allowance,))
        connection.execute("""
            CREATE TABLE charges (
                plan_sha256 TEXT NOT NULL,
                ordinal INTEGER NOT NULL CHECK (ordinal BETWEEN 1 AND 6),
                session_id TEXT NOT NULL,
                output TEXT NOT NULL,
                role TEXT NOT NULL,
                target TEXT NOT NULL,
                request_sha256 TEXT NOT NULL,
                decision_path TEXT NOT NULL,
                decision_sha256 TEXT NOT NULL,
                decision_bytes INTEGER NOT NULL,
                returned INTEGER NOT NULL DEFAULT 0 CHECK (returned IN (0, 1)),
                PRIMARY KEY (plan_sha256, ordinal)
            )
            """)
    return path


# a complete decision pin binds the file location as well as the bytes
def _decision_pin(value):
    if not isinstance(value, Mapping) or set(value) != {"path", "sha256", "bytes"}:
        raise AdmissionRefused("invalid decision pin")
    path, digest, size = value["path"], value["sha256"], value["bytes"]
    if (
        type(path) is not str
        or not Path(path).is_absolute()
        or not _is_digest(digest)
        or type(size) is not int
        or not 1 <= size <= 2**63 - 1
    ):
        raise AdmissionRefused("invalid decision pin")
    return path, digest, size


# a check from the owner must bind every dispatch field before accounting
def _match_dispatch(dispatch, expected, output):
    if type(expected) is not ExpectedDispatch:
        raise AdmissionRefused("trusted role expectation is missing")
    if (
        type(expected.request) is not bytes
        or type(dispatch.request) is not bytes
        or not dispatch.request
        or dispatch.request != expected.request
    ):
        raise AdmissionRefused("dispatch request differs from the trusted role request")
    target = dispatch.target
    if (
        not isinstance(target, Path)
        or not isinstance(expected.target, Path)
        or str(target) != str(expected.target)
        or target.parent != output
        or target.resolve() != target
        or not target.is_dir()
    ):
        raise AdmissionRefused("dispatch target differs from the trusted role target")
    decision = _decision_pin(dispatch.decision)
    if decision != _decision_pin(expected.decision):
        raise AdmissionRefused("dispatch decision differs from the trusted role decision")
    return str(target), sha256(dispatch.request).hexdigest(), *decision


# one committed row both claims the role and spends the shared allowance
def _claim(connection, plan_sha256, ordinal, session_id, output, role, binding):
    limit = connection.execute("SELECT version, allowance FROM ledger WHERE singleton = 1").fetchone()
    if limit is None or limit[0] != 1 or type(limit[1]) is not int or limit[1] < 1:
        raise AdmissionRefused("invalid owner ledger")
    last = connection.execute(
        """SELECT ordinal, session_id, output, returned FROM charges
           WHERE plan_sha256 = ? ORDER BY ordinal DESC LIMIT 1""",
        (plan_sha256,),
    ).fetchone()
    previous = None if ordinal == 1 else (ordinal - 1, session_id, output, 1)
    if last != previous:
        raise AdmissionRefused("duplicate attempt, interrupted role, or role out of sequence")
    charged = connection.execute("SELECT COUNT(*) FROM charges").fetchone()[0]
    if charged >= limit[1]:
        raise AdmissionRefused("shared ledger allowance exhausted")
    connection.execute(
        """INSERT INTO charges (
               plan_sha256, ordinal, session_id, output, role, target,
               request_sha256, decision_path, decision_sha256, decision_bytes
           ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
        (plan_sha256, ordinal, session_id, output, role, *binding),
    )


# the bridge needs an owner bound context that preserves the dispatch identity
def make_admission(
    *, ledger_path, plan_sha256, output, expected_for_role, stop_requested, check_freshness
):
    ledger_path = _absolute_path(ledger_path)
    output = _absolute_path(output)
    if not ledger_path.is_file() or ledger_path.is_relative_to(output):
        raise ValueError("use an existing common owner ledger outside the sequence output")
    if not _is_digest(plan_sha256):
        raise ValueError("a frozen lowercase SHA-256 plan digest is required")
    if not all(map(callable, (expected_for_role, stop_requested, check_freshness))):
        raise TypeError("trusted expectation, stop, and freshness callbacks are required")
    session_id = uuid4().hex
    output_name = str(output)

    # downstream phases must follow a role that returned to this same caller
    @contextmanager
    def admit(dispatch):
        role = dispatch.role
        if type(role) is not str or role not in ORDER:
            raise AdmissionRefused("unknown dispatch role")
        ordinal = ORDER.index(role) + 1
        with _transaction(ledger_path) as connection:
            expected = expected_for_role(role)
            binding = _match_dispatch(dispatch, expected, output)
            _claim(connection, plan_sha256, ordinal, session_id, output_name, role, binding)
            if stop_requested() is not False:
                raise AdmissionRefused("owner stop is active or unknown")
            if check_freshness(plan_sha256, role) is not True:
                raise AdmissionRefused("owner evidence is stale or unknown")
            if stop_requested() is not False:
                raise AdmissionRefused("owner stop changed during freshness check")
        yield dispatch
        with _transaction(ledger_path) as connection:
            updated = connection.execute(
                """UPDATE charges SET returned = 1
                   WHERE plan_sha256 = ? AND ordinal = ? AND session_id = ? AND returned = 0""",
                (plan_sha256, ordinal, session_id),
            )
            if updated.rowcount != 1:
                raise AdmissionRefused("committed charge missing at context exit")

    # the bridge calls this after its final dispatch checks and immediately before the observer
    def recheck_stop():
        if stop_requested() is not False:
            raise AdmissionRefused("owner stop is active or unknown at invocation")

    admit.recheck_stop = recheck_stop
    return admit
