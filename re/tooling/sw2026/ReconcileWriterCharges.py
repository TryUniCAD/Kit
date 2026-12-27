# SPDX-License-Identifier: MIT
import argparse
from contextlib import closing
from datetime import datetime
from hashlib import sha256
import json
from os import fstat
from pathlib import Path
import re
import sqlite3
import stat


# The contract comes from the inspected Kit source revision.
CONTRACT_REVISION = "52e1a96fa0303839d5091f2e620d918b2c5051a2"

# The pinned selector distinguishes the final dispatch from its worker role.
ORDER = (
    "ControlBefore", "EditControl", "CandidateGenerated",
    "ControlAfter", "CandidateReopen", "FinalControl",
)

# The writer uses the same event schema for all thirteen journal entries.
JOURNAL_SCHEMA = "kit.sw2026.writer-dispatch-journal.v1"

# The runner retains eight selector states, including the reopen-preparation state.
DECISION_SCHEMA = "kit.sw2026.writer-sequence-decision.v1"

# These are the writer record limits and a private limit for the ledger snapshot.
JSON_LIMIT = 64 * 1024
RECORD_LIMIT = 16 * 1024 * 1024
LEDGER_LIMIT = 32 * 1024 * 1024

# Matching the journal preserves the selector's terminal review state.
PENDING = "observations_complete_pending_owner_review"


# All contract violations use a single refusal at the process boundary.
def require(condition, message):
    if not condition:
        raise ValueError(message)


# Independently retained file and plan pins use lowercase SHA-256.
def digest_pin(value):
    return type(value) is str and re.fullmatch(r"[a-f0-9]{64}", value) is not None


# Owner sessions and journal attempts each carry a separate UUID hex value.
def identifier(value):
    return type(value) is str and re.fullmatch(r"[0-9a-f]{32}", value) is not None


# These bytes match the selector and journal encoder at the pinned revision.
def canonical(value):
    return (
        json.dumps(value, sort_keys=True, ensure_ascii=False, allow_nan=False, separators=(",", ":"))
        + "\n"
    ).encode("utf-8")


# Duplicate object keys make the evidence ambiguous.
def unique_pairs(pairs):
    result = dict(pairs)
    require(len(result) == len(pairs), "duplicate JSON key")
    return result


# Nonfinite values do not have a canonical representation in the writer contract.
def record(raw, *, exact=False):
    parsed = json.loads(raw.decode("utf-8"), object_pairs_hook=unique_pairs)
    require(type(parsed) is dict, "expected a JSON object")
    encoded = canonical(parsed)
    require(not exact or raw == encoded, "expected canonical journal or decision JSON")
    return parsed


# A reread detects ordinary file replacement as well as edited bytes.
def fingerprint(info):
    return (info.st_dev, info.st_ino, info.st_size, info.st_mtime_ns, info.st_ctime_ns)


# Pin paths are local absolute names with no aliases or redirected ancestors.
def directory(path):
    require(path.is_absolute() and ".." not in path.parts, f"invalid directory path: {path}")
    if path.drive.startswith("\\\\"):
        raise ValueError("use a local volume for offline reconciliation")
    for entry in (*reversed(path.parents), path):
        info = entry.lstat()
        require(stat.S_ISDIR(info.st_mode) and not getattr(info, "st_file_attributes", 0) & 0x400,
                f"directory is missing or redirected: {entry}")
    require(path.resolve(strict=True) == path, f"directory is aliased: {path}")


# Bounded reads verify that the opened file is the same one named by the path.
def stable_read(path, limit):
    directory(path.parent)
    initial = path.lstat()
    require(stat.S_ISREG(initial.st_mode) and initial.st_nlink == 1
            and not getattr(initial, "st_file_attributes", 0) & 0x400,
            f"expected a regular unlinked file: {path}")
    require(initial.st_size <= limit, f"file exceeds its size limit: {path}")
    with path.open("rb") as stream:
        opened = fstat(stream.fileno())
        require(fingerprint(opened)[:4] == fingerprint(initial)[:4], f"file changed before open: {path}")
        raw = stream.read(initial.st_size + 1)
        after = fstat(stream.fileno())
    final = path.lstat()
    require(len(raw) == initial.st_size and fingerprint(opened) == fingerprint(after)
            and fingerprint(initial) == fingerprint(final),
            f"file changed during read: {path}")
    return raw, fingerprint(final)


# The audit rereads every input before returning a reconciliation result.
class Evidence:
    # Each file is remembered by identity, size limit and content digest.
    def __init__(self):
        self.seen = {}

    # Repeated references must lead to the same snapshot bytes.
    def read(self, path, limit, expected_sha=None):
        raw, identity = stable_read(path, limit)
        digest = sha256(raw).hexdigest()
        require(expected_sha is None or digest == expected_sha, f"SHA-256 differs: {path}")
        previous = self.seen.setdefault(path, (identity, digest, limit))
        require(previous[:2] == (identity, digest), f"evidence changed: {path}")
        return raw

    # A retained pin binds the exact expected path, length and bytes.
    def pinned(self, path, pin, limit=JSON_LIMIT):
        require(type(pin) is dict and set(pin) == {"path", "sha256", "bytes"}
                and pin["path"] == str(path) and digest_pin(pin["sha256"])
                and type(pin["bytes"]) is int and 0 <= pin["bytes"] <= limit,
                f"invalid file pin: {path}")
        raw = self.read(path, limit, pin["sha256"])
        require(len(raw) == pin["bytes"], f"file size differs: {path}")
        return raw

    # Recheck the read set after both sources have been joined.
    def recheck(self):
        for path, (_, digest, limit) in self.seen.items():
            self.read(path, limit, digest)


# A quiescent delete-journal snapshot has no SQLite state outside the main file.
def no_sidecars(ledger):
    for suffix in ("-journal", "-wal", "-shm"):
        try:
            ledger.with_name(ledger.name + suffix).lstat()
        except FileNotFoundError:
            continue
        raise ValueError(f"ledger has a SQLite sidecar: {suffix}")


# Deserialize pinned bytes so the verifier cannot write or repair the source database.
def ledger_rows(raw, plan, output):
    require(raw[:16] == b"SQLite format 3\0" and raw[18:20] == b"\x01\x01",
            "expected a delete-journal SQLite snapshot")
    with closing(sqlite3.connect(":memory:")) as db:
        db.deserialize(raw)
        db.execute("PRAGMA trusted_schema = OFF")
        db.execute("PRAGMA query_only = ON")
        require(db.execute("PRAGMA integrity_check").fetchall() == [("ok",)], "ledger integrity check failed")
        tables = dict(db.execute("SELECT name, type FROM main.sqlite_schema WHERE name IN ('ledger', 'charges')"))
        require(tables == {"ledger": "table", "charges": "table"}, "invalid WriterAdmission tables")
        budget = db.execute("SELECT singleton, version, allowance FROM ledger").fetchall()
        require(len(budget) == 1 and budget[0][:2] == (1, 1)
                and type(budget[0][2]) is int and budget[0][2] > 0, "invalid owner ledger")
        charged, identified = db.execute("SELECT count(*), count(plan_sha256) FROM charges").fetchone()
        require(charged == identified, "owner charge lacks a plan identity")
        require(charged <= budget[0][2], "ledger contains charges beyond its allowance")
        rows = db.execute(
            """SELECT ordinal, session_id, output, role, target, request_sha256,
                      decision_path, decision_sha256, decision_bytes, returned
               FROM charges WHERE plan_sha256 = ? ORDER BY ordinal""",
            (plan,),
        ).fetchall()
        require(len(rows) == len(ORDER), "the plan does not have exactly six charges")
        session = rows[0][1]
        require(identifier(session) and all(row[1:3] == (session, str(output)) for row in rows),
                "charges do not identify one owner session and output")
        for other_session, other_output in db.execute(
            "SELECT DISTINCT session_id, output FROM charges WHERE plan_sha256 <> ?", (plan,)
        ):
            require(type(other_output) is str and Path(other_output).is_absolute()
                    and ".." not in Path(other_output).parts and other_session != session and Path(other_output) != output,
                    "another plan shares the selected session or output")
        for index, (role, row) in enumerate(zip(ORDER, rows, strict=True), 1):
            require(type(row[0]) is int and row[0] == index and row[3] == role
                    and type(row[9]) is int and row[9] == 1,
                    f"charge {index} must be the returned {role} role")
        return session, rows


# All journal records must identify one common writer attempt.
def event(raw, kind, fields, attempt=None):
    value = record(raw, exact=True)
    require(set(value) == {"schema", "event", "attempt_id", *fields}
            and value["schema"] == JOURNAL_SCHEMA and value["event"] == kind
            and identifier(value["attempt_id"])
            and (attempt is None or value["attempt_id"] == attempt),
            f"invalid {kind} record or mixed journal attempts")
    return value


# Decision pointers are confined to the sequence's own numbered history.
def decision(evidence, output, number, pin):
    path = output / f"Decision{number:02d}" / "Decision.json"
    value = record(evidence.pinned(path, pin), exact=True)
    require(set(value) == {"schema", "phase_inputs", "previous", "observations", "decision"}
            and value["schema"] == DECISION_SCHEMA and type(value["decision"]) is dict,
            f"invalid selector decision: {path}")
    return value


# Record and custody files use the worker role and pin the worker's request spelling.
def check_worker(evidence, target, completed, request, started):
    worker_role = request["role"]
    observation = record(evidence.pinned(target / "Record.json", completed["record"], RECORD_LIMIT))
    require(observation["role"] == worker_role, "worker record role differs from the request")
    custody = record(evidence.pinned(target / "Custody.json", completed["custody"]))
    require(custody["schema"] == "kit.sw2026.encoder-worker-custody.v1"
            and custody["role"] == worker_role
            and custody["record_sha256"] == completed["record"]["sha256"]
            and custody["worker_log_sha256"] == completed["log"]["sha256"],
            "worker custody differs from journal")
    evidence.pinned(target / "Worker.log", completed["log"], RECORD_LIMIT)
    require(digest_pin(custody["request_sha256"]), "invalid worker request digest")
    raw_request = evidence.read(target / "Request.json", JSON_LIMIT, custody["request_sha256"])
    require(canonical(record(raw_request)) == canonical(request), "worker request differs from the selector request")
    times = (started["started_utc"], custody["worker_started_utc"],
             custody["worker_ended_utc"], completed["completed_utc"])
    start, worker_start, worker_end, end = [datetime.fromisoformat(value) for value in times]
    require(all(time.utcoffset() is not None and time.utcoffset().total_seconds() == 0
                for time in (start, worker_start, worker_end, end))
            and start <= worker_start < worker_end <= end, "worker interval differs from journal")


# Each completion pins its start and changing selector evidence.
def journal_rows(evidence, output, terminal_sha, charges):
    folder = output / "DispatchJournal"
    directory(folder)
    names = {"SequenceCompleted.json"}
    for index in range(1, len(ORDER) + 1):
        names.update((f"{index:02d}-Started.json", f"{index:02d}-Completed.json"))
    require({path.name for path in folder.iterdir()} == names, "incomplete or ambiguous dispatch journal roster")
    terminal = event(
        evidence.read(folder / "SequenceCompleted.json", JSON_LIMIT, terminal_sha),
        "sequence_completed", {"decision", "dispatches", "status", "write_verification", "capture_authorized"},
    )
    require(terminal["status"] == PENDING and terminal["write_verification"] == "pending"
            and terminal["capture_authorized"] is False
            and type(terminal["dispatches"]) is list and len(terminal["dispatches"]) == len(ORDER),
            "invalid sequence completion state")
    attempt = terminal["attempt_id"]
    matched = []
    observed = []
    targets = set()
    prior_pin = None
    phase = None
    for index, (role, pin, row) in enumerate(zip(ORDER, terminal["dispatches"], charges, strict=True), 1):
        ended = event(
            evidence.pinned(folder / f"{index:02d}-Completed.json", pin), "dispatch_completed",
            {"ordinal", "role", "start", "completed_utc", "accepting_decision", "record", "log", "custody"}, attempt,
        )
        began = event(
            evidence.pinned(folder / f"{index:02d}-Started.json", ended["start"]), "dispatch_started",
            {"ordinal", "role", "target", "decision", "request", "started_utc"}, attempt,
        )
        require(all(type(item["ordinal"]) is int and item["ordinal"] == index and item["role"] == role
                    for item in (began, ended)), f"journal role or ordinal differs for {role}")
        target = Path(began["target"])
        require(target.parent == output and began["target"] == str(target)
                and target.name.startswith(role + "-") and len(target.name) > len(role) + 1
                and target not in targets, f"invalid or ambiguous journal target for {role}")
        directory(target)
        targets.add(target)
        before_number = index - 1 + (index >= 5)
        before = decision(evidence, output, before_number, began["decision"])
        after = decision(evidence, output, before_number + 1, ended["accepting_decision"])
        if index == 1:
            phase = before["phase_inputs"]
            require(type(phase) is dict and set(phase) == {"path", "sha256", "bytes"}
                    and digest_pin(phase["sha256"]) and type(phase["bytes"]) is int and phase["bytes"] > 0,
                    "invalid retained phase-input pin")
        if index == 1:
            require(before["previous"] is None, "initial selector decision has a predecessor")
        elif index == 5:
            require(before["previous"] == prior_pin, "reopen decision has the wrong predecessor")
            waiting = {"status": "prepare_reopen_input", "completed": list(ORDER[:4]), "write_verification": "pending"}
            require(decision(evidence, output, 4, prior_pin)["decision"] == waiting,
                    "missing reopen preparation state")
        else:
            require(began["decision"] == prior_pin, "disconnected selector decision chain")
        require(after["previous"] == began["decision"]
                and before["phase_inputs"] == after["phase_inputs"] == phase,
                f"decision chain or phase identity differs for {role}")
        active = before["decision"]
        request = active["request"]
        worker_role = "ControlAfter" if role == "FinalControl" else role
        require(active == {"status": "phase_ready", "next_phase": role, "completed": list(ORDER[:index - 1]),
                           "write_verification": "pending", "request": request}
                and type(request) is dict and request["role"] == worker_role
                and canonical(before["observations"]) == canonical(observed),
                f"selector request or observation prefix differs for {role}")
        request_raw = canonical(request)
        request_pin = {"sha256": sha256(request_raw).hexdigest(), "bytes": len(request_raw)}
        require(canonical(began["request"]) == canonical(request_pin), f"canonical request pin differs for {role}")
        path_pin = began["decision"]
        require(row[4:9] == (str(target), request_pin["sha256"], path_pin["path"],
                             path_pin["sha256"], path_pin["bytes"])
                and type(row[8]) is int, f"owner charge binding differs for {role}")
        observed.append({"role": role, "request": request, "record": ended["record"], "custody": ended["custody"]})
        require(canonical(after["observations"]) == canonical(observed),
                f"accepting decision observations differ for {role}")
        check_worker(evidence, target, ended, request, began)
        matched.append({"ordinal": index, "role": role, "target": str(target),
                        "request_sha256": request_pin["sha256"], "decision": path_pin})
        prior_pin = ended["accepting_decision"]
    final = {"status": PENDING, "completed": list(ORDER), "next_phase": None, "request": None,
             "write_verification": "pending"}
    require(terminal["decision"] == prior_pin and after["decision"] == final, "terminal selector decision differs")
    folders = {folder, output / "ReopenInput", *targets, *(output / f"Decision{i:02d}" for i in range(8))}
    return attempt, phase, matched, names, folders


# The caller supplies owner-retained digests and can archive the stdout result.
def reconcile(output, ledger, plan, ledger_sha, terminal_sha, phase_inputs):
    directory(output)
    directory(ledger.parent)
    require(ledger.is_absolute() and not ledger.is_relative_to(output), "owner ledger must be outside sequence output")
    require(all(map(digest_pin, (plan, ledger_sha, terminal_sha))), "expected lowercase SHA-256 pins")
    no_sidecars(ledger)
    evidence = Evidence()
    session, charges = ledger_rows(evidence.read(ledger, LEDGER_LIMIT, ledger_sha), plan, output)
    attempt, phase, matched, journal_names, folders = journal_rows(evidence, output, terminal_sha, charges)
    require(plan == phase["sha256"], "owner plan SHA-256 differs from retained phase-input SHA-256")
    require(phase_inputs.is_absolute(), "expected an absolute phase-input path")
    evidence.pinned(phase_inputs, phase, RECORD_LIMIT)
    evidence.recheck()
    no_sidecars(ledger)
    require(set(output.iterdir()) == folders
            and {entry.name for entry in (output / "DispatchJournal").iterdir()} == journal_names,
            "sequence output or journal roster differs")
    for folder in folders:
        directory(folder)
    return {
        "contract_revision": CONTRACT_REVISION,
        "reconciliation": "six_returned_charges_matched",
        "status": PENDING,
        "write_verification": "pending",
        "capture_authorized": False,
        "plan_sha256": plan,
        "phase_inputs_sha256": phase["sha256"],
        "output": str(output),
        "owner_session_id": session,
        "attempt_id": attempt,
        "ledger_sha256": ledger_sha,
        "terminal_sha256": terminal_sha,
        "dispatches": matched,
    }


# A refused run emits only a diagnostic on stderr and a nonzero exit.
def main():
    parser = argparse.ArgumentParser(description="Reconcile a frozen writer admission ledger and dispatch journal.")
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--ledger", type=Path, required=True)
    parser.add_argument("--phase-inputs", type=Path, required=True)
    parser.add_argument("--plan-sha256", required=True)
    parser.add_argument("--ledger-sha256", required=True)
    parser.add_argument("--terminal-sha256", required=True)
    args = parser.parse_args()
    try:
        result = reconcile(args.output, args.ledger, args.plan_sha256, args.ledger_sha256, args.terminal_sha256, args.phase_inputs)
    except (OSError, ValueError, TypeError, KeyError, OverflowError, RecursionError, RuntimeError, sqlite3.Error) as error:
        parser.exit(2, f"reconciliation refused: {error}\n")
    print(json.dumps(result, indent=2, ensure_ascii=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
