# SPDX-License-Identifier: MIT
"""Compare two explicitly pinned, standalone exposure backups offline."""

import argparse
import time
import json
from pathlib import Path
import sqlite3
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ExposureSchema import TABLES
from InspectExposureBackup import pinned_snapshot


def rows(db, table, deadline):
    fields = [column[0] for column in TABLES[table]]
    order = ", ".join(name + " COLLATE BINARY" for name in fields[:-1])
    previous = None
    for row in db.execute(f"SELECT {', '.join(fields)} FROM {table} ORDER BY {order}"):
        if time.monotonic() >= deadline:
            raise TimeoutError("comparison timed out")
        if not all(isinstance(value, str) and value for value in row):
            raise ValueError("invalid exposure row")
        key = row[:-1]
        if previous is not None and key <= previous:
            raise ValueError("invalid key order")
        previous = key
        yield key, row[-1]


def differences(a, b, table, deadline):
    right = rows(b, table, deadline)
    current = next(right, None)
    for key, old in rows(a, table, deadline):
        while current is not None and current[0] < key:
            current = next(right, None)
        new = current[1] if current is not None and current[0] == key else None
        if new != old:
            yield key, old, new
    for _ in right:
        pass


def compare(a, b, deadline):
    counts = dict.fromkeys(
        (
            "exposure_missing_training",
            "exposure_missing_validation",
            "exposure_reassigned",
            "frozen_missing",
            "frozen_payload_changed",
            "event_missing_complete",
            "event_missing_pending",
            "event_missing_other_refusal",
            "event_pending_to_complete",
            "event_complete_to_pending",
            "event_other_changes",
        ),
        0,
    )
    for _, old, new in differences(a, b, "exposure", deadline):
        if new is not None:
            counts["exposure_reassigned"] += 1
        else:
            counts["exposure_missing_training" if old == "training" else "exposure_missing_validation"] += 1
    for _, _, new in differences(a, b, "frozen", deadline):
        counts["frozen_missing" if new is None else "frozen_payload_changed"] += 1
    for (_, slot), old, new in differences(a, b, "refused", deadline):
        marker = slot.startswith("@projection/")
        if new is None:
            kind = old if marker and old in ("pending", "complete") else "other_refusal"
            counts["event_missing_" + kind] += 1
        elif marker and {old, new} == {"pending", "complete"}:
            counts[f"event_{old}_to_{new}"] += 1
        else:
            counts["event_other_changes"] += 1
    return dict(counts, direction="a_to_b_only_no_chronology_inferred", recovery_or_approval="not_assessed")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--a", required=True)
    parser.add_argument("--a-sha256", required=True)
    parser.add_argument("--b", required=True)
    parser.add_argument("--b-sha256", required=True)
    parser.add_argument("--timeout", type=float, default=30)
    args = parser.parse_args()
    try:
        if not 0 < args.timeout <= 60:
            raise ValueError("invalid timeout")
        deadline = time.monotonic() + args.timeout
        with pinned_snapshot(Path(args.a), args.a_sha256, deadline) as a:
            with pinned_snapshot(Path(args.b), args.b_sha256, deadline) as b:
                result = compare(a, b, deadline)
        print(json.dumps(result, sort_keys=True))
    except (OSError, ValueError, sqlite3.Error, OverflowError):
        print("comparison refused: invalid, inaccessible, unpinned, or unsupported backup", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
