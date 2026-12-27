# SPDX-License-Identifier: MIT

from contextlib import closing
from hashlib import sha256
import json
from pathlib import PurePosixPath, PureWindowsPath
import re
import sqlite3
import stat
import time

from ExposureSchema import CheckSchema

from NativeAcceptance.Records import ReadBytes
from Records import digest
from TrainingInventory import CheckTraining


def IsDigest(value):
    return isinstance(value, str) and re.fullmatch(r"[a-f0-9]{64}", value) is not None


def Require(condition, reason):
    if not condition:
        raise ValueError(reason)


def ObjectPairs(pairs):
    result = {}
    for key, value in pairs:
        Require(key not in result, "duplicate JSON key")
        result[key] = value
    return result


def RejectConstant(value):
    raise ValueError("nonfinite JSON value: " + value)


def Metadata(raw):
    value = json.loads(raw, object_pairs_hook=ObjectPairs, parse_constant=RejectConstant)
    Require(isinstance(value, dict), "expected a JSON object")
    return value


# A metadata path is used only as a comparison key, even when it names a reachable file.
def PathKey(value):
    Require(isinstance(value, str) and "\0" not in value, "invalid metadata path")
    path = PureWindowsPath(value)
    if not path.is_absolute():
        path = PurePosixPath(value)
    Require(path.is_absolute() and ".." not in path.parts, "expected an absolute metadata path")
    return path


def PinMap(value):
    Require(isinstance(value, dict), "invalid pin map")
    pins = {}
    for name, identity in value.items():
        key = PathKey(name)
        Require(key not in pins and IsDigest(identity), "duplicate path or invalid SHA-256 in pin map")
        pins[key] = identity
    return pins


def StoreState(path):
    identity = path.lstat()
    Require(stat.S_ISREG(identity.st_mode) and identity.st_nlink == 1
            and not getattr(identity, "st_file_attributes", 0) & 0x400
            and path.resolve(strict=True) == path,
            "supply an existing standalone Exposure.sqlite3 without redirects or links")
    for suffix in ("-wal", "-shm", "-journal"):
        try:
            path.with_name(path.name + suffix).lstat()
        except FileNotFoundError:
            continue
        raise ValueError("SQLite sidecar present. Supply a standalone rollback-mode copy")
    return (identity.st_dev, identity.st_ino, identity.st_size, identity.st_mtime_ns, identity.st_ctime_ns)


def OpenCopy(path):
    with path.open("rb") as source:
        header = source.read(20)
    Require(header[:16] == b"SQLite format 3\x00" and header[18:20] == b"\x01\x01",
            "expected a standalone SQLite rollback-mode copy, including when WAL sidecars are absent")
    return sqlite3.connect(path.as_uri() + "?mode=ro&immutable=1", uri=True)


def FrozenInputs(db, baseline):
    tables = {name for name, in db.execute(
        "SELECT name FROM pragma_table_list WHERE schema='main' AND type='table'"
    )}
    Require({"exposure", "frozen", "refused"} <= tables, "missing independent rule store tables")
    rows = db.execute(
        "SELECT CASE WHEN length(CAST(payload AS BLOB)) <= 4194304 THEN payload END "
        "FROM frozen WHERE identity=? LIMIT 2", (baseline,)
    ).fetchall()
    Require(rows, "unknown frozen baseline")
    Require(len(rows) == 1 and isinstance(rows[0][0], str), "invalid frozen record")
    record = Metadata(rows[0][0])
    Require(digest(record) == baseline, "frozen baseline changed")
    Require(record.get("control_exposure_version") == 2, "baseline lacks edit exposure metadata")
    rules = record["registry"]["rules"]
    Require(isinstance(rules, dict) and rules and not any(slot.startswith("@projection/") for slot in rules),
            "missing rule roster or reserved projection slot")
    fields, held = record["fields"], record["held"]
    Require(isinstance(fields, dict) and set(fields) == set(rules) and isinstance(held, dict)
            and all(isinstance(names, list) and names and all(isinstance(name, str) and name for name in names)
                    and len(names) == len(set(names)) for names in fields.values()),
            "missing or invalid frozen field roster or worker holds")
    Require(all(isinstance(rule, dict) and isinstance(rule.get("worker"), str) and rule["worker"]
                and IsDigest(rule.get("rule")) for rule in rules.values()), "invalid frozen rule identity")
    pins, gate = PinMap(record["pins"]), PinMap(record["gate"])
    Require(gate and PathKey(record["supervisor"]) in pins, "missing gate or supervisor pins")
    for name in ("runner", "reader"):
        PathKey(record[name])
    Require(isinstance(record["reader_revision"], str) and record["reader_revision"]
            and isinstance(record["manifests"], dict), "missing reader revision or manifest roster")
    Require(all(pins[key] == gate[key] for key in pins.keys() & gate.keys()), "conflicting frozen pin values")
    return record, pins | gate


def InspectStore(path, baseline, report, backup_pin):
    before = StoreState(path)
    if backup_pin is not None:
        from InspectExposureBackup import pinned_snapshot
        report["expected_backup_sha256"] = backup_pin
        inspection = pinned_snapshot(path, backup_pin, time.monotonic() + 30)
    else:
        inspection = closing(OpenCopy(path))
    with inspection as db:
        db.execute("PRAGMA trusted_schema=OFF")
        db.execute("PRAGMA query_only=ON")
        if backup_pin is None:
            CheckSchema(db)
        record, pins = FrozenInputs(db, baseline)
        for slot, rule in record["registry"]["rules"].items():
            refused = db.execute("SELECT 1 FROM refused WHERE baseline=? AND slot=?",
                                 (baseline, slot)).fetchone()
            if rule["worker"] in record["held"]:
                report["held_slots"][slot] = "frozen_worker_hold"
            elif refused:
                report["held_slots"][slot] = "persisted_slot_refusal"
        try:
            CheckTraining(db, record)
        except (ValueError, KeyError, TypeError) as error:
            report["training_inventory"] = "mismatch"
            report["issues"].append({"check": "training_inventory", "reason": str(error)})
        else:
            report["training_inventory"] = "matches_frozen_baseline"
    Require(StoreState(path) == before, "standalone store changed during inspection")
    if len(report["held_slots"]) == len(record["registry"]["rules"]):
        report["issues"].append({"check": "slot_roster", "reason": "all frozen slots are held"})
    report["frozen_pin_count"] = len(pins)
    return pins


def InspectSnapshot(path, expected, baseline, report):
    raw = ReadBytes(path)
    actual = sha256(raw).hexdigest()
    report["snapshot_sha256"] = actual
    Require(actual == expected, "snapshot SHA-256 differs")
    snapshot = Metadata(raw)
    Require(snapshot.get("baseline") == baseline, "snapshot names a different baseline")
    status = snapshot.get("status")
    Require(status in ("returned", "held"), "snapshot has no completed return")
    if status == "held":
        report["issues"].append({"check": "snapshot", "reason": "snapshot reports a hold"})
    cohorts = snapshot.get("cohorts")
    Require(isinstance(cohorts, list) and cohorts, "snapshot has no cohort metadata")
    declared, names = {}, set()
    for index, entry in enumerate(cohorts, 1):
        try:
            Require(isinstance(entry, dict), "invalid cohort metadata")
            run = PathKey(entry["run"])
            name = run.name.casefold() if isinstance(run, PureWindowsPath) else run.name
            Require(name and name not in names, "missing or repeated catalogue run name")
            names.add(name)
            Require(entry.get("status") == "returned", "cohort has no completed return")
            completed, cases, verified = (entry.get(field) for field in ("completed", "cases", "verified"))
            Require(all(type(value) is int for value in (completed, cases, verified))
                    and completed > 0 and cases > 0 and 0 <= verified <= cases,
                    "missing or inconsistent completion and verification counts")
            required = {"AuthoringPlan.json", "AuthoringRun.json", "Supervisor.json",
                        "Registry.json", "SolidWorksHost.json", "AuthoringSubmissions.json"}
            hashes, result = entry["hashes"], entry["result_sha256"]
            Require(isinstance(hashes, dict) and set(hashes) == required
                    and all(IsDigest(value) for value in hashes.values()) and IsDigest(result),
                    "missing or invalid cohort file hashes or result SHA-256")
        except (ValueError, KeyError, TypeError) as error:
            report["issues"].append({"check": "snapshot_cohort", "cohort": index, "reason": str(error)})
            continue
        report["returned_cohorts"] += 1
        report["declared_verified_cases"] += verified
        declared.update({run / filename: value for filename, value in hashes.items()})
        declared[run / "CatalogueResult.json"] = result
    if report["declared_verified_cases"] < 2:
        report["issues"].append({"check": "snapshot_roster",
                                 "reason": "metadata declares fewer than two verified cases"})
    return declared


def ComparePins(frozen, observed, report, origin):
    shared = frozen.keys() & observed.keys()
    count = len(shared)
    mismatches = 0
    for key in sorted(shared, key=str):
        if frozen[key] != observed[key]:
            mismatches += 1
            report["issues"].append({"check": "pin_change", "origin": origin, "key": str(key),
                                     "frozen_sha256": frozen[key], "observed_sha256": observed[key]})
    report["pin_comparisons"][origin] = count
    return count - mismatches


def InspectObservations(args, frozen, report, owner_mode):
    coverage = report["pin_observation_coverage"]
    expected = getattr(args, "pin_observations_sha256", None)
    if owner_mode or expected is not None:
        report["expected_pin_observations_sha256"] = expected
        Require(owner_mode, "--pin-observations-sha256 requires --owner-mode")
        Require(IsDigest(expected), "owner mode requires a separate lowercase --pin-observations-sha256")
        Require(args.pin_observations is not None, "owner mode requires --pin-observations")
    if args.pin_observations is None:
        return

    raw = ReadBytes(args.pin_observations)
    actual = sha256(raw).hexdigest()
    report["pin_observations_sha256"] = actual
    if owner_mode:
        coverage["digest_matches"] = actual == expected
        Require(coverage["digest_matches"], "pin observations SHA-256 differs")

    observed = PinMap(Metadata(raw))
    coverage["observed_paths"] = len(observed)
    if frozen:
        coverage["covered_paths"] = len(frozen.keys() & observed.keys())
        coverage["missing_paths"] = len(frozen.keys() - observed.keys())
        coverage["unexpected_paths"] = len(observed.keys() - frozen.keys())
    Require(observed, "pin observations are empty")
    if not frozen:
        Require(not owner_mode, "frozen pin map unavailable for owner mode")
        return
    coverage["matching_paths"] = ComparePins(frozen, observed, report, "supplied_observations")
    Require(coverage["unexpected_paths"] == 0, "observations contain keys outside the frozen pin map")
    if owner_mode:
        Require(coverage["missing_paths"] == 0, "observations do not cover every frozen pin path")


def Readiness(args):
    owner_mode = getattr(args, "owner_mode", False)
    report = dict(baseline=args.baseline, expected_snapshot_sha256=args.snapshot_sha256,
                  mode="owner" if owner_mode else "metadata",
                  pin_observation_coverage=dict(frozen_paths=None, observed_paths=None, covered_paths=0,
                                                matching_paths=0, missing_paths=None, unexpected_paths=None,
                                                digest_matches=None),
                  eligibility="not_established", authorization="not_established",
                  native_acceptance="not_established", training_inventory="not_established",
                  returned_cohorts=0, declared_verified_cases=0, held_slots={}, pin_comparisons={},
                  issues=[], deferred=[
                      "Rehash frozen inputs, inspect pinned checkouts, and rebuild registry and manifest rosters",
                      "Authenticate controller receipts and catalogue results and establish disjoint exposure identities",
                      "Obtain owner authorization, apply reservation rules, and run independent projections and native comparisons",
                  ])
    frozen, declared = {}, {}
    try:
        frozen = InspectStore(args.store.absolute() / "Exposure.sqlite3", args.baseline, report, args.backup_sha256)
    except (OSError, sqlite3.Error, ValueError, KeyError, TypeError, RecursionError) as error:
        report["training_inventory"] = "not_established"
        report["issues"].append({"check": "frozen_store", "reason": str(error)})
    try:
        declared = InspectSnapshot(args.snapshot, args.snapshot_sha256, args.baseline, report)
    except (OSError, ValueError, KeyError, TypeError, RecursionError) as error:
        report["issues"].append({"check": "snapshot", "reason": str(error)})
    ComparePins(frozen, declared, report, "snapshot_metadata")
    if frozen:
        report["pin_observation_coverage"]["frozen_paths"] = len(frozen)
        report["pin_observation_coverage"]["missing_paths"] = len(frozen)
    try:
        InspectObservations(args, frozen, report, owner_mode)
    except (OSError, ValueError, KeyError, TypeError, RecursionError) as error:
        report["issues"].append({"check": "pin_observations", "reason": str(error)})
    report["status"] = "held" if report["issues"] else "metadata_checked"
    return report
