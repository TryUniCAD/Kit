# SPDX-License-Identifier: MIT
"""Inspect a completed exposure backup without restoring or changing it."""

import argparse
from contextlib import closing, contextmanager
from hashlib import sha256
import json
import os
from pathlib import Path
import re
import sqlite3
import sys
import tempfile
import time

sys.path.insert(0, str(Path(__file__).resolve().parent))
from BackupExposure import canonical, store_digest
from ExposureSchema import CheckSchema
from TrainingInventory import CheckTraining


def companions(path):
    if path.name.lower().endswith(("-wal", "-shm", "-journal")):
        raise ValueError("backup cannot be a SQLite companion file")
    if any(os.path.lexists(str(path) + suffix) for suffix in ("-wal", "-shm", "-journal")):
        raise ValueError("backup has a SQLite companion file")


def image(path, deadline, destination=None):
    companions(path)
    if path.resolve(strict=True) != path.absolute() or not path.is_file():
        raise ValueError("redirected or missing backup")
    with path.open("rb") as stream:
        before = os.fstat(stream.fileno())
        digest = sha256()
        header = None
        while True:
            if time.monotonic() >= deadline:
                raise TimeoutError("inspection timed out")
            block = stream.read(1024 * 1024)
            if not block:
                break
            if header is None:
                header = block[:100]
            digest.update(block)
            if destination is not None:
                destination.write(block)
        after = os.fstat(stream.fileno())
    current = path.stat()
    stamp = lambda s: (s.st_dev, s.st_ino, s.st_size, s.st_mtime_ns)
    if stamp(before) != stamp(after) or stamp(after) != stamp(current):
        raise ValueError("backup changed during inspection")
    companions(path)
    if not header or len(header) < 100 or header[:16] != b"SQLite format 3\x00" or header[18:20] not in (b"\x01\x01", b"\x02\x02"):
        raise ValueError("unsupported SQLite backup header")
    return digest.hexdigest(), stamp(after)


@contextmanager
def pinned_database(path, file_pin, deadline):
    if not re.fullmatch("[0-9a-f]{64}", file_pin):
        raise ValueError("invalid file pin")
    with tempfile.TemporaryDirectory(prefix="exposure-inspect-") as directory:
        private = Path(directory) / "snapshot.sqlite"
        with private.open("xb") as stream:
            actual, stamp = image(path, deadline, stream)
        if actual != file_pin:
            raise ValueError("independent file fingerprint mismatch")
        if image(private, deadline)[0] != file_pin:
            raise ValueError("private copy fingerprint mismatch")
        with closing(sqlite3.connect(private.as_uri() + "?mode=ro&immutable=1", uri=True)) as db:
            db.set_progress_handler(lambda: int(time.monotonic() >= deadline), 1000)
            db.execute("PRAGMA trusted_schema=OFF")
            db.execute("PRAGMA query_only=ON")
            yield db
    current, current_stamp = image(path, deadline)
    if current_stamp != stamp or current != file_pin:
        raise ValueError("backup changed during inspection")
    if time.monotonic() >= deadline:
        raise TimeoutError("inspection timed out")


@contextmanager
def pinned_snapshot(path, file_pin, deadline):
    with pinned_database(path, file_pin, deadline) as db:
        CheckSchema(db)
        yield db


def inspect(path, file_pin, baseline_path, baseline_pin, store_pin, timeout):
    if not 0 < timeout <= 60:
        raise ValueError("timeout must be greater than zero and at most 60 seconds")
    if not all(re.fullmatch("[0-9a-f]{64}", pin) for pin in (file_pin, baseline_pin, store_pin)):
        raise ValueError("expected fingerprints must be lowercase SHA-256")
    baseline = json.loads(baseline_path.read_bytes())
    if not isinstance(baseline, dict) or sha256(canonical(baseline)).hexdigest() != baseline_pin:
        raise ValueError("independent baseline fingerprint mismatch")
    deadline = time.monotonic() + timeout
    with pinned_snapshot(path, file_pin, deadline) as db:
        row = db.execute("SELECT payload FROM frozen WHERE identity=?", (baseline_pin,)).fetchone()
        if row is None or canonical(json.loads(row[0])) != canonical(baseline):
            raise ValueError("backup baseline differs from independent baseline")
        CheckTraining(db, baseline)
        if store_digest(db, deadline) != store_pin:
            raise ValueError("backup differs from independent store fingerprint")
    return {"sha256": file_pin, "baseline_sha256": baseline_pin, "store_sha256": store_pin,
            "eligibility": "not_assessed", "recovery": "not_assessed", "freshness": "not_assessed"}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--backup", type=Path, required=True)
    parser.add_argument("--file-sha256", required=True)
    parser.add_argument("--baseline", type=Path, required=True)
    parser.add_argument("--baseline-sha256", required=True)
    parser.add_argument("--store-sha256", required=True)
    parser.add_argument("--timeout", type=float, default=10)
    args = parser.parse_args()
    try:
        result = inspect(args.backup, args.file_sha256, args.baseline, args.baseline_sha256,
                         args.store_sha256, args.timeout)
    except (OSError, sqlite3.Error, ValueError, KeyError, TypeError, TimeoutError) as error:
        parser.exit(1, "inspection refused: " + str(error) + "\n")
    print(json.dumps(result, sort_keys=True))


if __name__ == "__main__":
    main()
