# SPDX-License-Identifier: MIT
"""Create a checked exposure snapshot; no recovery or eligibility is implied."""

import argparse
from contextlib import closing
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
from TrainingInventory import CheckTraining
from ExposureSchema import CheckSchema, TABLES


def canonical(value):
    return json.dumps(
        value, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False
    ).encode("utf-8")


def store_digest(db, deadline):
    digest = sha256(b"{")
    for index, table in enumerate(sorted(TABLES)):
        if index:
            digest.update(b",")
        digest.update(canonical(table) + b":[")
        columns = ", ".join(field[0] for field in TABLES[table])
        for number, row in enumerate(db.execute(f"SELECT {columns} FROM {table} ORDER BY {columns}")):
            if time.monotonic() >= deadline:
                raise TimeoutError("inventory check timed out")
            if not all(isinstance(v, str) and v for v in row):
                raise ValueError("invalid store row")
            if number:
                digest.update(b",")
            digest.update(canonical(row))
        digest.update(b"]")
    digest.update(b"}")
    return digest.hexdigest()


def unused(output):
    if output.name.lower().endswith(("-wal", "-shm", "-journal")):
        raise ValueError("output cannot be a SQLite companion file")
    if any(os.path.lexists(str(output) + suffix) for suffix in ("", "-journal", "-wal", "-shm")):
        raise ValueError("output or companion file already exists")


def create(source, output, baseline_path, baseline_id, expected_store, timeout):
    if not 0 < timeout <= 60:
        raise ValueError("timeout must be greater than zero and at most 60 seconds")
    if not all(re.fullmatch("[0-9a-f]{64}", x) for x in (baseline_id, expected_store)):
        raise ValueError("expected fingerprints must be lowercase SHA-256")
    record = json.loads(baseline_path.read_bytes())
    if not isinstance(record, dict) or sha256(canonical(record)).hexdigest() != baseline_id:
        raise ValueError("independent baseline fingerprint mismatch")
    if source.resolve(strict=True) != source.absolute() or not source.is_file():
        raise ValueError("redirected or missing exposure store")
    source = source.absolute()
    output = output.absolute()
    if output.parent.resolve(strict=True) != output.parent:
        raise ValueError("redirected output directory")
    unused(output)
    deadline = time.monotonic() + timeout

    def progress(status, remaining, total):
        if time.monotonic() >= deadline:
            raise TimeoutError("backup timed out")

    fd, tempname = tempfile.mkstemp(prefix=".exposure-", suffix=".sqlite", dir=output.parent)
    os.close(fd)
    temporary = Path(tempname)
    try:
        with closing(sqlite3.connect(source.as_uri() + "?mode=ro", uri=True, timeout=min(timeout, 1))) as src:
            with closing(sqlite3.connect(temporary, timeout=min(timeout, 1))) as dst:
                src.backup(dst, pages=128, progress=progress, sleep=0.05)
                dst.set_progress_handler(lambda: int(time.monotonic() >= deadline), 1000)
                dst.execute("PRAGMA trusted_schema=OFF")
                CheckSchema(dst)
                row = dst.execute("SELECT payload FROM frozen WHERE identity=?", (baseline_id,)).fetchone()
                if row is None or canonical(json.loads(row[0])) != canonical(record):
                    raise ValueError("snapshot baseline differs from independent baseline")
                CheckTraining(dst, record)
                actual = store_digest(dst, deadline)
                if actual != expected_store:
                    raise ValueError("snapshot differs from independent store fingerprint")
                dst.set_progress_handler(None, 0)
        if time.monotonic() >= deadline:
            raise TimeoutError("backup timed out")
        with temporary.open("rb") as f:
            digest = sha256()
            for block in iter(lambda: f.read(1024 * 1024), b""):
                if time.monotonic() >= deadline:
                    raise TimeoutError("backup digest timed out")
                digest.update(block)
        unused(output)
        os.link(temporary, output)
        return {
            "sha256": digest.hexdigest(),
            "store_sha256": actual,
            "baseline_sha256": baseline_id,
            "eligibility": "not_assessed",
            "recovery": "not_assessed",
        }
    finally:
        temporary.unlink(missing_ok=True)
        for suffix in ("-journal", "-wal", "-shm"):
            Path(str(temporary) + suffix).unlink(missing_ok=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--baseline", required=True, type=Path)
    parser.add_argument("--baseline-sha256", required=True)
    parser.add_argument("--store-sha256", required=True)
    parser.add_argument("--timeout", type=float, default=10)
    args = parser.parse_args()
    try:
        result = create(
            args.source, args.output, args.baseline, args.baseline_sha256, args.store_sha256, args.timeout
        )
    except (OSError, sqlite3.Error, ValueError, KeyError, TypeError, TimeoutError) as error:
        parser.exit(1, "backup refused: " + str(error) + "\n")
    print(json.dumps(result, sort_keys=True))


if __name__ == "__main__":
    main()
