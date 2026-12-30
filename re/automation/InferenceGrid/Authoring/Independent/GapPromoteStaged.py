# SPDX-License-Identifier: MIT

import argparse
from contextlib import closing, contextmanager
import json
import os
from pathlib import Path
import re
import sqlite3
import sys
import tempfile
import time
import uuid

# The private helpers and pinned inspector must leave no bytecode in their source trees.
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from GapPairedRecovery import CHECKPOINT_FIELDS, INSPECTOR_FILES, canonical_path, file_pin, regular_file
from GapRecoveryRehearsal import hex_pin, parse, pin, read_regular

SCOPE = "synthetic_offline_rehearsal"
GENERATION = re.compile(r"[a-z][a-z0-9-]{0,31}\Z")
WORKSPACE = re.compile(r"smoke-[a-z0-9_-]+\Z")
MAX_DB_BYTES = 32 * 1024 * 1024
MAX_ROWS = 10_000
POINTER_FIELDS = {
    "scope", "action", "catalog_sha256", "active", "pairing_sha256",
    "previous_active", "previous_sha256",
}
FAILURES = (OSError, ValueError, sqlite3.Error, KeyError, TypeError, AttributeError,
            RecursionError, KeyboardInterrupt)


def pinned_json(path, expected=None):
    raw = read_regular(canonical_path(path))
    actual = pin(raw)
    if expected is not None and actual != expected:
        raise ValueError(f"{path.name} pin mismatch")
    return parse(raw), actual


def load_catalog(workspace, expected):
    if not hex_pin(expected):
        raise ValueError("catalog SHA-256 required")
    catalog, _ = pinned_json(workspace / "Generations.json", expected)
    if set(catalog) != {"scope", "generations"} or catalog["scope"] != SCOPE:
        raise ValueError("invalid synthetic generation catalog")
    roster = catalog["generations"]
    if not isinstance(roster, dict) or not 2 <= len(roster) <= 32:
        raise ValueError("invalid generation roster")
    for name, pins in roster.items():
        if (not GENERATION.fullmatch(name) or not isinstance(pins, dict)
                or set(pins) != {"pairing_sha256", "checkpoint_sha256", "custody_sha256"}
                or not all(hex_pin(value) for value in pins.values())):
            raise ValueError("invalid generation binding")
    return roster


def load_inspector(workspace):
    folder = canonical_path(workspace / "inspector")
    if {entry.name for entry in folder.iterdir()} != set(INSPECTOR_FILES):
        raise ValueError("unexpected inspector dependency")
    for name, expected in INSPECTOR_FILES.items():
        if file_pin(canonical_path(folder / name)) != expected:
            raise ValueError(f"unrecognized inspector source: {name}")
    import_path = sys.path[:]
    sys.path.insert(0, str(folder))
    try:
        from InspectExposureBackup import pinned_snapshot
        from BackupExposure import TABLES, canonical, store_digest
        from TrainingInventory import CheckTraining
    finally:
        sys.path[:] = import_path
    return pinned_snapshot, TABLES, canonical, store_digest, CheckTraining


def verify_config(stage, configuration, manifest_path, manifest_pin):
    if (set(configuration) != {"status", "manifest_sha256", "files"}
            or configuration["status"] != "config_only_verified"
            or configuration["manifest_sha256"] != manifest_pin):
        raise ValueError("invalid configuration pairing")
    inventory, inventory_pin = pinned_json(stage / "Inventory.json")
    if inventory != configuration:
        raise ValueError("staged configuration inventory differs from pairing")
    manifest, _ = pinned_json(manifest_path, manifest_pin)
    source_rows = manifest["files"]
    if not isinstance(source_rows, list) or not 1 <= len(source_rows) <= 256:
        raise ValueError("invalid manifest roster")
    expected = {}
    for source in source_rows:
        if set(source) != {"original", "backup", "sha256"} or not hex_pin(source["sha256"]):
            raise ValueError("invalid manifest row")
        original = source["original"]
        if not isinstance(original, str) or not Path(original).is_absolute() or original in expected:
            raise ValueError("invalid original path in manifest")
        expected[original] = source["sha256"]
    files = configuration["files"]
    if not isinstance(files, list) or len(files) != len(expected):
        raise ValueError("staged configuration roster differs from checkpoint")
    names = {"Pairing.json", "Inventory.json", "exposure.sqlite"}
    for index, row in enumerate(files):
        if set(row) != {"original", "restored", "sha256"}:
            raise ValueError("invalid staged configuration row")
        original = row["original"]
        name = f"{index:03d}.json"
        if (row["restored"] != name or not hex_pin(row["sha256"])
                or expected.pop(original, None) != row["sha256"]):
            raise ValueError("staged configuration differs from checkpoint manifest")
        pinned_json(stage / name, row["sha256"])
        names.add(name)
    if {entry.name for entry in stage.iterdir()} != names:
        raise ValueError("unexpected staged artifact or SQLite sidecar")
    return inventory_pin


def exposure_rows(database, baseline, checkpoint, inspector):
    snapshot, tables, canonical, store_digest, check_training = inspector
    if regular_file(database).stat().st_size > MAX_DB_BYTES:
        raise ValueError("exposure image exceeds synthetic size limit")
    baseline_pin = checkpoint["baseline_sha256"]
    if pin(canonical(baseline)) != baseline_pin:
        raise ValueError("baseline fingerprint mismatch")
    deadline = time.monotonic() + 10
    with snapshot(database, checkpoint["file_sha256"], deadline) as db:
        row = db.execute("SELECT payload FROM frozen WHERE identity=?", (baseline_pin,)).fetchone()
        if row is None or canonical(parse(row[0].encode("utf-8"))) != canonical(baseline):
            raise ValueError("frozen baseline binding differs")
        check_training(db, baseline)
        if store_digest(db, deadline) != checkpoint["store_sha256"]:
            raise ValueError("store fingerprint mismatch")
        result = {}
        for table, fields in tables.items():
            columns = ", ".join(field[0] for field in fields)
            rows = db.execute(f"SELECT {columns} FROM {table} LIMIT ?", (MAX_ROWS + 1,)).fetchall()
            if len(rows) > MAX_ROWS or any(not all(isinstance(value, str) and value for value in row)
                                          for row in rows):
                raise ValueError(f"invalid or oversized {table} inventory")
            result[table] = set(rows)
        return result


def verify_generation(workspace, name, pins, inspector):
    directory = canonical_path(workspace / "generations" / name)
    stage = canonical_path(directory / "stage")
    checkpoint, _ = pinned_json(directory / "Checkpoint.json", pins["checkpoint_sha256"])
    if set(checkpoint) != CHECKPOINT_FIELDS or not all(hex_pin(value) for value in checkpoint.values()):
        raise ValueError("invalid paired checkpoint")
    if not os.path.lexists(stage / "Pairing.json"):
        raise ValueError("stage has no pairing receipt")
    pairing, _ = pinned_json(stage / "Pairing.json", pins["pairing_sha256"])
    expected_exposure = {
        "sha256": checkpoint["file_sha256"], "baseline_sha256": checkpoint["baseline_sha256"],
        "store_sha256": checkpoint["store_sha256"],
        "eligibility": "not_assessed", "freshness": "not_assessed", "recovery": "not_assessed",
    }
    if (set(pairing) != {"status", "checkpoint_sha256", "inspector_sha256", "configuration", "exposure"}
            or pairing["status"] != "paired_staging_verified"
            or pairing["checkpoint_sha256"] != pins["checkpoint_sha256"]
            or pairing["inspector_sha256"] != INSPECTOR_FILES["InspectExposureBackup.py"]
            or pairing["exposure"] != expected_exposure):
        raise ValueError("stage does not bind to its retained paired checkpoint")
    inventory_pin = verify_config(
        stage, pairing["configuration"], directory / "Manifest.json", checkpoint["manifest_sha256"],
    )
    custody, _ = pinned_json(directory / "Custody.json", pins["custody_sha256"])
    if (set(custody) != {"scope", "checkpoint_sha256", "pending_claims", "reservations"}
            or custody["scope"] != SCOPE or custody["checkpoint_sha256"] != pins["checkpoint_sha256"]):
        raise ValueError("custody inventory does not bind to its retained paired checkpoint")
    baseline, baseline_file_pin = pinned_json(directory / "Baseline.json")
    rows = exposure_rows(canonical_path(stage / "exposure.sqlite"), baseline, checkpoint, inspector)
    rows["training"] = {row for row in rows["exposure"] if row[2] == "training"}
    for category in ("pending_claims", "reservations"):
        records = custody[category]
        if (not isinstance(records, dict) or len(records) > MAX_ROWS
                or any(not key or not hex_pin(value) for key, value in records.items())):
            raise ValueError(f"invalid {category} custody inventory")
        rows[category] = set(records.items())
    return rows, inventory_pin, baseline_file_pin


def require_retained(current, target):
    for category in ("training", "exposure", "frozen", "refused", "pending_claims", "reservations"):
        count = len(current[category] - target[category])
        if count:
            raise ValueError(f"target would withdraw or change {count} {category} record(s)")


def lock_identity(lock):
    stat = canonical_path(lock).stat()
    return stat.st_dev, stat.st_ino


def check_lock(lock, identity):
    if lock_identity(lock) != identity:
        raise ValueError("exclusive custody lock changed")


class Owned(ValueError):
    """Another process holds the workspace. Nothing was changed."""


def settle_rename(source, target):
    """Rename a folder that a scanner may hold open for a moment."""
    for attempt in range(20):
        try:
            os.rename(source, target)
            return
        except PermissionError:
            if attempt == 19:
                raise
            time.sleep(.05)


def retired_name(lock, owner):
    return lock.with_name(f".cutover-{owner}-{time.time_ns()}")


def acquire_lock(lock, owner):
    """Publish the lock together with its owner, so that no interruption leaves a lock of unknown origin."""
    if os.path.lexists(lock):
        raise FileExistsError(f"custody lock exists: {lock}")
    staged = retired_name(lock, owner)
    staged.mkdir(mode=0o700)
    try:
        (staged / "Owner.json").write_text(json.dumps({"owner": owner}), encoding="utf-8")
        settle_rename(staged, lock)
    except OSError:
        (staged / "Owner.json").unlink(missing_ok=True)
        staged.rmdir()
        raise


def lock_owner(lock):
    try:
        owner = parse(read_regular(canonical_path(lock) / "Owner.json")).get("owner")
    except (OSError, ValueError):
        return None
    return owner if isinstance(owner, str) else None


def release_lock(lock, owner):
    if lock_owner(lock) != owner:
        raise ValueError("custody lock belongs to another owner")
    retired = retired_name(lock, owner)
    settle_rename(lock, retired)
    (retired / "Owner.json").unlink()
    retired.rmdir()


@contextmanager
def custody(workspace):
    """Exclude every other promoter, deployment and recovery. The system ends this lock with its process."""
    folder = workspace / "Deploy"
    folder.mkdir(exist_ok=True)
    with closing(sqlite3.connect(folder / "Owner.sqlite3", timeout=0, isolation_level=None)) as db:
        try:
            db.execute("BEGIN EXCLUSIVE")
        except sqlite3.OperationalError as error:
            raise Owned("another promoter or deployment owns this workspace") from error
        yield


def check_pointer(value, roster, catalog_pin):
    if (set(value) != POINTER_FIELDS or value["scope"] != SCOPE or value["catalog_sha256"] != catalog_pin
            or value["active"] not in roster or value["pairing_sha256"] != roster[value["active"]]["pairing_sha256"]):
        raise ValueError("invalid active pointer binding")
    if value["action"] == "initialize":
        if value["previous_active"] is not None or value["previous_sha256"] is not None:
            raise ValueError("initial pointer has a predecessor")
    elif (value["action"] not in ("cutover", "rollback") or value["previous_active"] not in roster
          or value["previous_active"] == value["active"] or not hex_pin(value["previous_sha256"])):
        raise ValueError("invalid pointer history binding")


def load_active(active, history, args, roster):
    if args.action == "initialize":
        if args.expected_active != "absent" or os.path.lexists(active) or any(history.iterdir()):
            raise ValueError("initialization requires an absent active pointer and empty history")
        return None, None
    if not hex_pin(args.expected_active):
        raise ValueError("expected active SHA-256 required")
    current, _ = pinned_json(active, args.expected_active)
    check_pointer(current, roster, args.catalog_sha256)
    if current["previous_sha256"] is not None:
        previous, _ = pinned_json(history / f'{current["previous_sha256"]}.json', current["previous_sha256"])
        check_pointer(previous, roster, args.catalog_sha256)
        if previous["active"] != current["previous_active"]:
            raise ValueError("pointer predecessor differs from history")
    if current["active"] == args.target:
        raise ValueError("target generation is already active")
    if args.action == "rollback" and (current["action"] != "cutover" or current["previous_active"] != args.target):
        raise ValueError("rollback target must be the immediate predecessor of a cutover")
    raw = read_regular(canonical_path(active))
    if pin(raw) != args.expected_active:
        raise ValueError("active pointer changed during read")
    return current, raw


def read_active(active):
    try:
        return read_regular(canonical_path(active))
    except FileNotFoundError:
        if os.path.lexists(active):
            raise
        return None


def read_history(history, roster, catalog_pin):
    records = {}
    for path in canonical_path(history).iterdir():
        sha = path.stem
        if path.suffix != ".json" or not hex_pin(sha):
            raise ValueError(f"unexpected pointer history entry: {path.name}")
        value, _ = pinned_json(path, sha)
        check_pointer(value, roster, catalog_pin)
        records[sha] = value
    for value in records.values():
        previous = value["previous_sha256"]
        if previous is not None and (previous not in records
                                     or records[previous]["active"] != value["previous_active"]):
            raise ValueError("archived pointer predecessor differs from history")
    return {f"{sha}.json" for sha in records}


def verify_stages(workspace, names, roster, inspector, expected=None):
    verified = {}
    errors = []
    for name in names:
        try:
            verified[name] = verify_generation(workspace, name, roster[name], inspector)
            if expected is not None and verified[name] != expected[name]:
                raise ValueError("verified stage changed")
        except FAILURES as error:
            errors.append(f"{name}: {error or type(error).__name__}")
    if errors:
        raise ValueError("; ".join(errors))
    if len(names) == 2:
        target, current = names
        require_retained(verified[current][0], verified[target][0])
    return verified


def durable_file(parent, raw, owner=None):
    prefix = f".pointer-{owner}-" if owner else ".pointer-"
    with tempfile.NamedTemporaryFile(mode="wb", prefix=prefix, dir=parent, delete=False) as stream:
        path = Path(stream.name)
        try:
            stream.write(raw)
            stream.flush()
            os.fsync(stream.fileno())
        except OSError:
            stream.close()
            path.unlink()
            raise
    return path


def archive_pointer(history, raw, owner):
    path = history / f"{pin(raw)}.json"
    temporary = durable_file(history, raw, owner)
    try:
        try:
            os.link(temporary, path)
        except FileExistsError:
            if read_regular(canonical_path(path)) != raw:
                raise ValueError("existing pointer history would be overwritten")
    finally:
        temporary.unlink()


def publish_pointer(temporary, active, previous):
    if previous is None:
        os.link(temporary, active)
    else:
        os.replace(temporary, active)


def rehearsal_workspace(path):
    root = Path.home().resolve(strict=True) / "KitRecoveryRehearsals"
    if path.parent != root or not WORKSPACE.fullmatch(path.name):
        raise ValueError("workspace must be a synthetic smoke directory under ~/KitRecoveryRehearsals")
    canonical_path(root)
    return canonical_path(path)


def verify_authority(workspace, lock, identity, active, expected_active, expected_history, catalog_pin, roster):
    check_lock(lock, identity)
    if read_active(active) != expected_active:
        raise ValueError("active pointer changed at publication boundary")
    if read_history(workspace / "History", roster, catalog_pin) != expected_history:
        raise ValueError("pointer history changed at publication boundary")
    if load_catalog(workspace, catalog_pin) != roster:
        raise ValueError("generation catalog changed at publication boundary")


def cleanup_path(path, operation, errors):
    try:
        operation()
    except FAILURES as error:
        errors.append({"path": str(path), "error": str(error) or type(error).__name__})


def rehearse(args):
    if not args.exclusive_custody:
        raise ValueError("--exclusive-custody is required for the entire rehearsal")
    workspace = rehearsal_workspace(args.workspace)
    with custody(workspace):
        return switch_pointer(args, workspace, "standalone-" + uuid.uuid4().hex)


def switch_pointer(args, workspace, owner):
    """Move the pointer. The caller holds custody() and can prove later that this owner left a lock or file behind."""
    active = workspace / "Active.json"
    lock = workspace / ".CutoverLock"
    acquire_lock(lock, owner)
    identity = temporary = pointer = candidate = None
    old_tempdir = tempfile.tempdir
    publication = "not_attempted"
    verified_after = False
    failure = None
    cleanup_errors = []
    try:
        identity = lock_identity(lock)
        history = canonical_path(workspace / "History")
        tempfile.tempdir = str(canonical_path(workspace / "Scratch"))
        roster = load_catalog(workspace, args.catalog_sha256)
        if args.target not in roster:
            raise ValueError("target is absent from the pinned generation catalog")
        current, previous = load_active(active, history, args, roster)
        history_names = read_history(history, roster, args.catalog_sha256)
        inspector = load_inspector(workspace)
        old_name = None if current is None else current["active"]
        names = (args.target,) if current is None else (args.target, old_name)
        verified = verify_stages(workspace, names, roster, inspector)
        previous_pin = None if previous is None else pin(previous)
        pointer = {
            "scope": SCOPE, "action": args.action, "catalog_sha256": args.catalog_sha256,
            "active": args.target, "pairing_sha256": roster[args.target]["pairing_sha256"],
            "previous_active": old_name, "previous_sha256": previous_pin,
        }
        raw = (json.dumps(pointer, sort_keys=True) + "\n").encode("utf-8")
        candidate = pin(raw)
        temporary = durable_file(workspace, raw, owner)
        if previous is not None:
            archive_pointer(history, previous, owner)
            history_names.add(f"{previous_pin}.json")
        verify_authority(workspace, lock, identity, active, previous, history_names, args.catalog_sha256, roster)
        verify_stages(workspace, names, roster, inspector, verified)
        if read_regular(canonical_path(temporary)) != raw:
            raise ValueError("pending pointer changed before publication")
        check_lock(lock, identity)
        if read_active(active) != previous:
            raise ValueError("active pointer changed before publication")
        publication = "unknown"
        try:
            publish_pointer(temporary, active, previous)
        except OSError as error:
            try:
                observed = read_active(active)
            except FAILURES as observation_error:
                raise ValueError(f"{error}; active pointer could not be read: {observation_error}") from error
            if observed == previous:
                publication = "not_committed"
            raise
        publication = "committed"
        verify_stages(workspace, names, roster, inspector, verified)
        verify_authority(workspace, lock, identity, active, raw, history_names, args.catalog_sha256, roster)
        verified_after = True
    except FAILURES as error:
        failure = str(error) or type(error).__name__
    finally:
        tempfile.tempdir = old_tempdir
        if temporary is not None:
            cleanup_path(temporary, lambda: temporary.unlink(missing_ok=True), cleanup_errors)
        if identity is not None:
            def release():
                check_lock(lock, identity)
                release_lock(lock, owner)

            cleanup_path(lock, release, cleanup_errors)
        else:
            cleanup_errors.append({"path": str(lock), "error": "could not verify identity of acquired lock"})

    if verified_after:
        status = "pointer_switched_cleanup_failed" if cleanup_errors else "pointer_switched"
        result = {"status": status, "active_sha256": candidate, **pointer}
    elif publication in ("committed", "unknown"):
        result = {"status": "publication_unverified", "candidate_sha256": candidate, "error": failure}
    else:
        result = {"status": "blocked", "error": failure}
    result["publication"] = publication
    if cleanup_errors:
        result["cleanup_errors"] = cleanup_errors
    return result


def main():
    parser = argparse.ArgumentParser(description="Rehearse a synthetic paired recovery cutover", allow_abbrev=False)
    parser.add_argument("action", choices=("initialize", "cutover", "rollback"))
    parser.add_argument("--workspace", type=Path, required=True)
    parser.add_argument("--catalog-sha256", required=True)
    parser.add_argument("--expected-active", required=True)
    parser.add_argument("--target", required=True)
    parser.add_argument("--exclusive-custody", action="store_true",
                        help="attest that no other process can modify the workspace during this run")
    try:
        result = rehearse(parser.parse_args())
    except FAILURES as error:
        result = {"status": "blocked", "publication": "not_attempted",
                  "error": str(error) or type(error).__name__}
    print(json.dumps(result))
    return {"pointer_switched": 0, "blocked": 2}.get(result["status"], 3)


if __name__ == "__main__":
    sys.exit(main())
