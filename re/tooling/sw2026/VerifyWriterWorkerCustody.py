from datetime import datetime, timezone
from pathlib import Path

from NativeAcceptance.Records import ReadBytes
from PrepareWriterReopenInput import EXPECTATION_LIMIT, RECORD_LIMIT, canonical_json, check_directories, digest, read_record


def timestamp(value):
    if type(value) is not str:
        raise ValueError("worker timestamp must be UTC")
    parsed = datetime.fromisoformat(value)
    if parsed.utcoffset() is None or parsed.utcoffset().total_seconds() != 0:
        raise ValueError("worker timestamp must be UTC")
    epoch = datetime(1601, 1, 1, tzinfo=timezone.utc)
    delta = parsed.astimezone(timezone.utc) - epoch
    return (delta.days * 86400 + delta.seconds) * 10000000 + delta.microseconds * 10


def verify_worker(path, expected_request, record, record_pin):
    path = Path(path)
    if path.name != "Record.json":
        raise ValueError("worker observation must be named Record.json")
    check_directories(path)
    folder = path.parent
    raw_custody = ReadBytes(folder / "Custody.json", EXPECTATION_LIMIT)
    custody = read_record(raw_custody)
    keys = {"schema", "role", "worker_pid", "worker_started_utc", "worker_ended_utc", "worker_exit_code",
            "timed_out", "request_sha256", "record_sha256", "worker_log_sha256"}
    if (type(custody) is not dict or set(custody) != keys
            or custody["schema"] != "kit.sw2026.encoder-worker-custody.v1"
            or custody["role"] != expected_request["role"]
            or type(custody["worker_pid"]) is not int or custody["worker_pid"] <= 0
            or type(custody["worker_exit_code"]) is not int or custody["worker_exit_code"] != 0
            or custody["timed_out"] is not False):
        raise ValueError("worker custody is invalid or unsuccessful")
    request_raw = ReadBytes(folder / "Request.json", EXPECTATION_LIMIT)
    record_raw = ReadBytes(path, RECORD_LIMIT)
    log_raw = ReadBytes(folder / "Worker.log", RECORD_LIMIT)
    if (canonical_json(read_record(request_raw)) != canonical_json(expected_request)
            or digest(request_raw) != custody["request_sha256"]
            or digest(record_raw) != custody["record_sha256"]
            or digest(record_raw) != record_pin["sha256"]
            or digest(log_raw) != custody["worker_log_sha256"]):
        raise ValueError("worker custody files or request differ")
    start, end = timestamp(custody["worker_started_utc"]), timestamp(custody["worker_ended_utc"])
    native_start = int(record["oracle_identity"]["started"].removeprefix("windows:"))
    native_end = record["exit"]["exit_filetime"]
    if not start <= native_start < native_end <= end:
        raise ValueError("native lifetime falls outside worker custody")
    return {"path": str(folder / "Custody.json"), "sha256": digest(raw_custody), "bytes": len(raw_custody)}, (start, end)


def verify_workers(records, pins, requests):
    custody, intervals = {}, {}
    for role, record in records.items():
        request = requests["ControlAfter" if role == "FinalControl" else role]
        custody[role], intervals[role] = verify_worker(pins[role]["path"], request, record, pins[role])
    ordered = sorted(records, key=lambda role: int(records[role]["oracle_identity"]["started"].removeprefix("windows:")))
    if any(intervals[left][1] >= intervals[right][0] for left, right in zip(ordered, ordered[1:])):
        raise ValueError("worker lifetimes overlap or differ from native sequencing")
    return custody
