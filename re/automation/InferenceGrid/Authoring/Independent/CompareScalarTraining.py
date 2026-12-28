# SPDX-License-Identifier: MIT
"""Count exact scalar archive matches in a pinned, frozen training inventory."""

import argparse
from hashlib import sha256
import json
from pathlib import Path
import re
import sqlite3
import sys
import time

sys.path.insert(0, str(Path(__file__).resolve().parent))
from BackupExposure import canonical, store_digest
from InspectExposureBackup import pinned_database, pinned_snapshot
from ScalarExposure import Checkpoint
from TrainingInventory import CheckTraining, TrainingRows


def require(condition):
    if not condition:
        raise ValueError("unverified comparison inputs")


def unique(pairs):
    result = dict(pairs)
    require(len(pairs) == len(result))
    return result


def digest(value):
    return isinstance(value, str) and re.fullmatch("[0-9a-f]{64}", value)


def read_seal(path, pin):
    require(path.is_file() and path.resolve(strict=True) == path)
    with path.open("rb") as stream:
        raw = stream.read(4097)
    require(len(raw) <= 4096 and sha256(raw).hexdigest() == pin)
    seal = json.loads(raw, object_pairs_hook=unique)
    require(isinstance(seal, dict) and set(seal) == {"count", "sha256"})
    require(type(seal["count"]) is int and seal["count"] > 0 and digest(seal["sha256"]))
    return seal


def scalar_sources(db, seal):
    objects = db.execute(
        "SELECT name, type FROM sqlite_schema WHERE name NOT GLOB 'sqlite_*' AND type != 'index'"
    ).fetchall()
    require(objects == [("sources", "table")])
    columns = db.execute(
        "SELECT name, upper(type), [notnull], pk, hidden FROM pragma_table_xinfo('sources') ORDER BY cid"
    ).fetchall()
    require(columns == [("digest", "TEXT", 0, 1, 0), ("first_seen", "TEXT", 1, 0, 0)])
    require(db.execute("PRAGMA integrity_check").fetchall() == [("ok",)])
    require(Checkpoint(db) == seal)
    sources = {row[0] for row in db.execute("SELECT digest FROM sources")}
    require(len(sources) == seal["count"] and all(map(digest, sources)))
    return sources


def frozen_training(db, baseline):
    row = db.execute("SELECT payload FROM frozen WHERE identity COLLATE BINARY=?", (baseline,)).fetchone()
    require(row and isinstance(row[0], str))
    record = json.loads(row[0], object_pairs_hook=unique)
    require(sha256(canonical(record)).hexdigest() == baseline)
    rules = record["registry"]["rules"]
    require(isinstance(rules, dict) and all(k and not k.startswith("@projection/") for k in rules))
    workers = {rule["worker"] for rule in rules.values()}
    require(all(isinstance(w, str) and w and not w.startswith("@projection/") for w in workers))
    held = record["held"]
    require(isinstance(held, dict) and set(held) < workers)
    CheckTraining(db, record)
    training = TrainingRows(db, workers - set(held))
    # A nonbinary owner collation must not make a reservation look like training.
    for worker, owner in db.execute("SELECT DISTINCT worker COLLATE BINARY, owner COLLATE BINARY "
                                    "FROM exposure WHERE owner='training'"):
        if worker in training:
            require(owner == "training")
    return training, len(held)


def compare(args):
    deadline = time.monotonic() + 60
    seal = read_seal(args.seal, args.seal_sha256)
    with pinned_database(args.scalar, args.scalar_sha256, deadline) as scalar, \
            pinned_snapshot(args.exposure, args.exposure_sha256, deadline) as exposure:
        sources = scalar_sources(scalar, seal)
        require(store_digest(exposure, deadline) == args.store_sha256)
        training, held = frozen_training(exposure, args.baseline_sha256)
        any_worker = set()
        every_worker = sources.copy()
        for tokens in training.values():
            archives = {token[8:] for token in tokens if token.startswith("archive:")}
            require(all(map(digest, archives)))
            any_worker.update(sources & archives)
            every_worker.intersection_update(archives)
    require(read_seal(args.seal, args.seal_sha256) == seal)
    return dict(observed=len(sources), active_workers=len(training), held_workers=held,
                present_any_active=len(any_worker), present_all_active=len(every_worker),
                missing_from_all_active=len(sources) - len(any_worker),
                scope="exact archive matches in frozen training only",
                eligibility="not_assessed", complete_inventory="unverified",
                capture_authorized=False, native_acceptance="not_established")


class Parser(argparse.ArgumentParser):
    def error(self, message):
        raise ValueError("invalid arguments")


def main():
    parser = Parser(description=__doc__, allow_abbrev=False)
    for name in ("scalar", "seal", "exposure"):
        parser.add_argument("--" + name, type=Path, required=True)
    for name in ("scalar", "seal", "exposure", "baseline", "store"):
        parser.add_argument("--" + name + "-sha256", required=True)
    try:
        args = parser.parse_args()
        require(sum(arg.startswith("--") for arg in sys.argv[1:]) == 8)
        require(all(p.is_absolute() for p in (args.scalar, args.seal, args.exposure)))
        require(all(digest(v) for k, v in vars(args).items() if k.endswith("_sha256")))
        report = compare(args)
    except (OSError, sqlite3.Error, ValueError, KeyError, TypeError, RecursionError, OverflowError):
        parser.exit(3, "comparison refused: snapshot inputs or training pins could not be verified\n")
    print(json.dumps(report, sort_keys=True))


if __name__ == "__main__":
    main()
