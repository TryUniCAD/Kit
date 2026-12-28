# SPDX-License-Identifier: LicenseRef-PolyForm-Strict-1.0.0
# SPDX-FileCopyrightText: Copyright (c) 2026 Odin Glynn-Martin, Stephen Harcourt, James Harcourt
#
# This SPDX license identifier and copyright notice must not be
# removed, altered, or obscured. Doing so is a material breach of
# the PolyForm Strict License 1.0.0 and voids all licenses granted
# to you under it immediately and permanently.

from argparse import ArgumentParser, Namespace
from contextlib import closing
import json
import os
import tempfile
from pathlib import Path
import sys

# direct execution preserves the existing research import boundary
KAuthoring = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(KAuthoring), str(KAuthoring.parents[1])]

# a separate gate can be deployed without changing capture or supervisor ownership
def Main():
    parser = ArgumentParser(allow_abbrev=False)
    parser.add_argument("store", type=Path)
    commands = parser.add_subparsers(dest="command", required=True)
    freeze = commands.add_parser("freeze", allow_abbrev=False)
    freeze.add_argument("config", type=Path)
    freeze.add_argument("--training-inventory", help="custodian training-only inventory on a private store copy")
    freeze.add_argument("--training-inventory-sha256", help="independently retained inventory digest")
    freeze.add_argument("--training-baseline", type=Path, help="independently retained prior baseline JSON")
    freeze.add_argument("--training-baseline-sha256", help="independent prior baseline fingerprint")
    freeze.add_argument("--training-store-sha256", help="independent logical exposure store fingerprint")
    verify = commands.add_parser("verify", allow_abbrev=False)
    verify.add_argument("baseline")
    verify.add_argument("snapshot", type=Path)
    for command in (freeze, verify):
        for field in ("scalar-store", "scalar-seal"):
            command.add_argument("--" + field, type=Path, action="append")
            command.add_argument("--" + field + "-sha256", action="append")
    readiness = commands.add_parser("readiness", allow_abbrev=False)
    readiness.add_argument("baseline")
    readiness.add_argument("snapshot", type=Path)
    readiness.add_argument("--snapshot-sha256", required=True)
    readiness.add_argument("--immutable-copy", action="store_true", required=True,
                           help="attest that the store is a standalone copy with no writers")
    readiness.add_argument("--backup-sha256", help="independently retained SQLite backup digest")
    readiness.add_argument("--pin-observations", type=Path,
                           help="compare separately supplied path-to-SHA-256 metadata")
    readiness.add_argument("--owner-mode", action="store_true",
                           help="require digest-verified observations covering every frozen pin path")
    readiness.add_argument("--pin-observations-sha256",
                           help="independently retained digest of the exact observation file bytes, required in owner mode")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    scalar = None
    if args.command in ("verify", "freeze"):
        fields = (args.scalar_store, args.scalar_store_sha256, args.scalar_seal, args.scalar_seal_sha256)
        if any(fields):
            if not all(v and len(v) == 1 for v in fields):
                parser.error("supply exactly one scalar store, seal and each independent digest")
            from VerifyRules import ScalarExclusion, CheckScalar, ScalarSnapshotError
            scalar = ScalarExclusion(*(v[0] for v in fields))
            import sqlite3
            def checked_sources():
                try:
                    return CheckScalar(scalar)
                except ScalarSnapshotError:
                    parser.exit(1, "scalar exposure snapshot refused\n")
            if not scalar.database.is_absolute() or not scalar.seal.is_absolute():
                parser.error("absolute snapshot paths required")
            database = args.store.resolve() / "Exposure.sqlite3"
            reserved = {Path(str(path) + suffix).resolve() for path in (database, scalar.database, scalar.seal)
                        for suffix in ("", "-wal", "-shm", "-journal")}
            live = [Path(str(database) + s) for s in ("", "-wal", "-shm", "-journal")]
            if args.output.resolve() in reserved or any(
                    p.resolve() == q.resolve() or (p.exists() and q.exists() and p.samefile(q))
                    for p in (scalar.database, scalar.seal) for q in live):
                parser.error("overlapping scalar inputs or publication")
            exclusions = checked_sources()

    if args.command == "freeze" and ((args.training_inventory is None) !=
                                     (args.training_inventory_sha256 is None)):
        parser.error("provide both training inventory options")
    if args.command == "freeze":
        evidence = (args.training_inventory, args.training_inventory_sha256, args.training_baseline,
                    args.training_baseline_sha256, args.training_store_sha256)
        if any(value is not None for value in evidence) and not all(value is not None for value in evidence):
            parser.error("provide all training custody and independent history options")
    if not args.store.is_dir() or args.output.exists() or args.output.is_symlink():
        parser.error("use an existing evidence store and an unused report path")
    if args.command == "readiness":
        from FrozenReadiness import IsDigest, Readiness

        if not IsDigest(args.baseline) or not IsDigest(args.snapshot_sha256):
            parser.error("provide lowercase SHA-256 pins for the baseline and snapshot")
        if args.output.resolve().is_relative_to(args.store.resolve()):
            parser.error("write the readiness report outside the input store")
    output = args.output.absolute()
    if not output.name or (hasattr(os.path, "isreserved") and os.path.isreserved(output.name)):
        parser.error("use a valid unused report path")
    store_dir = args.store.resolve(strict=True)
    if output.parent.samefile(store_dir) and output.name.casefold() in {
        "exposure.sqlite3" + suffix for suffix in ("", "-wal", "-shm", "-journal")
    }:
        parser.error("report path is reserved for the exposure database")
    temporary = None
    probe = None
    try:
        fd, name = tempfile.mkstemp(prefix="." + output.name + ".", suffix=".tmp", dir=output.parent)
        temporary = Path(name)
        try:
            probe_path = temporary.with_name(temporary.name + ".link")
            os.link(temporary, probe_path)
            probe = probe_path
            probe.unlink()
            probe = None
            if output.exists() or output.is_symlink():
                raise FileExistsError(str(output))
            if args.command == "readiness":
                result = Readiness(args)
            else:
                from ExposureStore import ExposureStore
                from FreezeRules import FreezeRules
                from VerifyRules import VerifyRules

                database = store_dir / "Exposure.sqlite3"
                custody = None
                if args.command == "freeze" and args.training_inventory is not None:
                    from time import monotonic
                    import sqlite3
                    from InspectExposureBackup import inspect, pinned_snapshot
                    from TrainingScopePrecheck import training_scope

                    try:
                        custody = training_scope(Namespace(inventory=args.training_inventory,
                                                          inventory_sha256=args.training_inventory_sha256,
                                                          selection=str(args.config), evidence_dir=str(args.store)))
                        file_pin = custody["files"][database]
                        inspect(database, file_pin, args.training_baseline, args.training_baseline_sha256,
                                args.training_store_sha256, 30)
                        with pinned_snapshot(database, file_pin, monotonic() + 30) as checked:
                            row = checked.execute("SELECT payload FROM frozen WHERE identity=?",
                                                  (args.training_baseline_sha256,)).fetchone()
                            prior = json.loads(row[0])
                            workers = set(custody["summary"]["workers"])
                            active = {rule["worker"] for rule in prior["registry"]["rules"].values()} - set(prior["held"])
                            retained = {row[0] for row in checked.execute(
                                "SELECT DISTINCT worker FROM exposure WHERE owner='training'")}
                            if active != workers or not retained <= active:
                                raise ValueError("training history continuity is unverified for the custody roster")
                    except (OSError, sqlite3.Error, ValueError, TypeError, KeyError, RecursionError, TimeoutError) as error:
                        parser.exit(1, f"training custody precheck refused: {error}\n")
                with closing(ExposureStore(database)) as store:
                    if args.command == "freeze":
                        if scalar is None:
                            result = FreezeRules(args.config, store, custody=custody)
                        else:
                            try:
                                result = FreezeRules(args.config, store, custody=custody, scalar_exclusion=scalar)
                            except ScalarSnapshotError:
                                parser.exit(1, "scalar exposure snapshot refused\n")
                    elif scalar is None:
                        result = VerifyRules(store, args.baseline, args.snapshot, store_dir)
                    else:
                        try:
                            result = VerifyRules(store, args.baseline, args.snapshot, store_dir,
                                                 scalar_exclusion=scalar)
                        except ScalarSnapshotError:
                            parser.exit(1, "scalar exposure snapshot refused\n")
                        except (OSError, sqlite3.Error, TypeError, ValueError, RecursionError,
                                TimeoutError, KeyError, RuntimeError, IndexError):
                            parser.exit(1, "guarded validation evidence refused\n")
            with os.fdopen(fd, "w", encoding="utf-8") as target:
                fd = None
                json.dump(result, target, indent=2, sort_keys=True, allow_nan=False)
                target.write("\n")
                target.flush()
                os.fsync(target.fileno())
            if scalar is not None and checked_sources() != exclusions:
                parser.exit(1, "scalar exclusions changed before publication\n")
            os.link(temporary, output)
        finally:
            if fd is not None:
                os.close(fd)
    finally:
        if probe is not None:
            probe.unlink(missing_ok=True)
        if temporary is not None:
            temporary.unlink(missing_ok=True)
    print(json.dumps(dict(status=result["status"], baseline=result["baseline"])))
    return 3 if result["status"] == "held" else 0


if __name__ == "__main__":
    sys.exit(Main())
