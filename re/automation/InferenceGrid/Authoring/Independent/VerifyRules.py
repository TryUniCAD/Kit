# SPDX-License-Identifier: LicenseRef-PolyForm-Strict-1.0.0
# SPDX-FileCopyrightText: Copyright (c) 2026 Odin Glynn-Martin, Stephen Harcourt, James Harcourt
#
# This SPDX license identifier and copyright notice must not be
# removed, altered, or obscured. Doing so is a material breach of
# the PolyForm Strict License 1.0.0 and voids all licenses granted
# to you under it immediately and permanently.

from hashlib import sha256
import json
from pathlib import Path, PurePosixPath
from re import fullmatch
import subprocess
import sys
from tempfile import TemporaryDirectory
from time import monotonic
from typing import NamedTuple

from CaseEvidence import CaseEvidence, CaseToken, ControlTokens, CompareNative
from CycleContext import Load
from OperationFields import Require
from ReplayRetained import Candidates, ReadBytes, Result, SourceKey
from ResearchRules import Index
from RetainedCycle import Clean
from Records import digest
from TrainingCustodyReplay import CheckTrainingCustody
from TrainingInventory import CheckTraining

OBSERVATION_VERSION = 1


# qualification expires when its frozen worker or any source evidence changes
def CheckFrozen(record):
    Require(record.get("control_exposure_version") == 2, "baseline lacks edit exposure, freeze again before validation")
    custody_files = CheckTrainingCustody(record)
    for path, expected in (record["pins"] | record["gate"]).items():
        if custody_files.get(path) != expected:
            Require(sha256(ReadBytes(Path(path))).hexdigest() == expected, "frozen exposure input changed")
    supervisor = Path(record["supervisor"])
    settings = Load(supervisor)
    Clean(Path(record["runner"]), settings["revision"])
    Clean(Path(record["reader"]), record["reader_revision"])
    for root, expected in record["manifests"].items():
        Require(sorted(str(p.resolve(strict=True)) for p in Path(root).rglob("Report.json")) == expected,
                "worker exposure roster changed")
    Require(Index(settings, supervisor.parent) == record["registry"], "frozen registry changed")
    return settings


# the original worker executes its pinned rule without receiving validation measurements
def ProjectCase(record, slot, sample, directory):
    item = record["registry"]["rules"][slot]
    root = Path(record["runner"])
    script = root / "re/automation/InferenceGrid/Authoring/ResearchRules.py"
    source = directory / (sample["source"] + ".SLDPRT")
    source.write_bytes(sample["raw"])
    command = [sys.executable, "-B", str(script), record["supervisor"], slot, str(source), sample["build"]]
    first = json.loads(subprocess.check_output(command, cwd=root, timeout=120))
    second = json.loads(subprocess.check_output(command, cwd=root, timeout=120))
    Require(first == second and first["rule"] == item["rule"], "changed or unstable learned projection")
    Require(first.get("source", sample["source"]) == sample["source"]
            and sha256(ReadBytes(source)).hexdigest() == sample["source"], "projection input changed")
    return first["fields"]


# every save and every projected field must match an independent native owner
def CompareCase(record, slot, case, directory, *, provenance=False):
    worker = record["registry"]["rules"][slot]["worker"]
    values, measurements, results = {}, {}, []
    for sample in case["samples"]:
        fields = ProjectCase(record, slot, sample, directory)
        Require(sorted(fields) == record["fields"][slot], "incomplete registered field roster")
        compared = CompareNative(worker, fields, sample["native"])
        Require(not values or set(values) == set(compared), "partial field coverage")
        for key, value in compared.items():
            values.setdefault(key, set()).add(value)
        result = dict(source=sample["source"], checkpoint=sample["checkpoint"], fields=fields,
                      native=digest(sample["native"]))
        if provenance:
            observed = CompareNative(worker, fields, sample["native"], observations=True)
            for key, value in observed.items():
                measurements.setdefault(key, set()).add(value)
            result.update(measurement=sample["measurement"], bundle=sample["bundle"],
                          measured=observed, build=sample["build"])
        results.append(result)
    Require(values and all(len(v) >= 2 for v in values.values()), "case lacks independent field edits")
    if provenance:
        Require(all(len(v) >= 2 for v in measurements.values()), "native observations lack independent field edits")
    return dict(source=case["source"], case=CaseToken(case["case"]), files=results)


# commit the first exposure before reading a case, including on repeat projections
def ClaimProjection(store, baseline, worker, tokens, owner):
    marker = "@projection/" + owner
    db = store.db
    db.execute("BEGIN IMMEDIATE")
    try:
        state = store.Refusal(baseline, marker)
        prior = [db.execute("SELECT owner FROM exposure WHERE worker=? AND token=?", (worker, token)).fetchone()
                 for token in tokens]
        fresh = state is None and not any(prior)
        replay = state == "complete" and all(row == (owner,) for row in prior)
        if not (fresh or replay):
            db.executemany("INSERT OR IGNORE INTO exposure VALUES (?, ?, ?)",
                           [(worker, token, owner) for token in tokens])
            db.execute("COMMIT")
            return None
        if fresh:
            db.execute("INSERT INTO refused VALUES (?, ?, 'pending')", (baseline, marker))
            db.executemany("INSERT INTO exposure VALUES (?, ?, ?)", [(worker, token, owner) for token in tokens])
        else:
            db.execute("UPDATE refused SET reason='pending' WHERE baseline=? AND slot=?", (baseline, marker))
        db.execute("COMMIT")
        return marker
    except BaseException:
        db.execute("ROLLBACK")
        raise


# canonical JSON survives report indentation changes and can exceed the metadata size limit
def ReportMarker(report):
    raw = json.dumps(report, sort_keys=True, separators=(",", ":"), allow_nan=False).encode("utf-8")
    return "@projection/report/" + sha256(raw).hexdigest()


# check the exact report before following any of its evidence paths
def CheckQualification(db, report, slot, *, scalar_exclusion=None):
    if "scalar_exclusions" in report or scalar_exclusion is not None:
        Require(isinstance(scalar_exclusion, ScalarExclusion) and report.get("scalar_exclusions") ==
                dict(store_sha256=scalar_exclusion.database_sha256, seal_sha256=scalar_exclusion.seal_sha256),
                "matching scalar exclusions required")
        CheckScalar(scalar_exclusion)
    baseline = report["baseline"]
    def state(key):
        return db.execute("SELECT reason FROM refused WHERE baseline=? AND slot=?", (baseline, key)).fetchone()

    Require(state(ReportMarker(report)) == ("complete",), "unsealed validation report")
    Require(slot in report["qualified"] and slot not in report["held"] and state(slot) is None,
            "validation slot is not qualified")
    row = db.execute("SELECT payload FROM frozen WHERE identity=?", (baseline,)).fetchone()
    Require(row is not None, "missing frozen baseline")
    record = json.loads(row[0])
    Require(digest(record) == baseline, "frozen baseline changed")
    CheckScalarBinding(record, scalar_exclusion)
    CheckTraining(db, record)
    owners = {digest(dict(baseline=baseline, slot=slot, source=evidence["source"]))
              for evidence in report["qualified"][slot]["evidence"]}
    Require(len(owners) >= 2 and all(state("@projection/" + owner) == ("complete",) for owner in owners),
            "incomplete projection history")


# keep the write transaction short while sealing only successfully compared evidence
def CompleteProjections(store, record, baseline, owners, markers, report, *, scalar_exclusion=None):
    db = store.db
    seal = ReportMarker(report)
    db.execute("BEGIN IMMEDIATE")
    try:
        CheckTraining(db, record)
        for slot in report["qualified"]:
            Require(store.Refusal(baseline, slot) is None, "validation slot was refused during comparison")
        for worker, tokens, owner in owners:
            store.CheckOwner(worker, tokens, owner)
        if scalar_exclusion is not None:
            CheckScalar(scalar_exclusion)
        for marker in markers:
            changed = db.execute("UPDATE refused SET reason='complete' WHERE baseline=? AND slot=? AND reason='pending'",
                                 (baseline, marker)).rowcount
            Require(changed == 1, "projection claim changed")
        db.execute("INSERT OR IGNORE INTO refused VALUES (?, ?, 'complete')", (baseline, seal))
        Require(store.Refusal(baseline, seal) == "complete", "report completion conflict")
        db.execute("COMMIT")
    except BaseException:
        db.execute("ROLLBACK")
        raise


# both external pins are needed to distinguish a checked snapshot from an arbitrary digest list
class ScalarExclusion(NamedTuple):
    database: Path
    database_sha256: str
    seal: Path
    seal_sha256: str


# every candidate must use the same verified scalar history
class ScalarSnapshotError(ValueError):
    pass


def ScalarPins(exclusion):
    return dict(store_sha256=exclusion.database_sha256, seal_sha256=exclusion.seal_sha256)


def CheckScalarBinding(record, exclusion):
    if exclusion is None and "scalar_exclusions" not in record:
        return
    Require(isinstance(exclusion, ScalarExclusion) and record.get("scalar_exclusions") == ScalarPins(exclusion),
            "scalar history does not match frozen baseline")
    directory = Path(__file__).resolve().parent
    for name in ("IndependentRules.py", "VerifyRules.py", "FreezeRules.py", "CompareScalarTraining.py",
                 "ScalarExposure.py", "InspectExposureBackup.py", "../OperationFields.py"):
        path = (directory / name).resolve(strict=True)
        Require(record["gate"].get(str(path)) == sha256(ReadBytes(path)).hexdigest(),
                "executing scalar gate is not frozen")


def CheckScalar(exclusion):
    import sqlite3

    try:
        return ReadScalar(exclusion)
    except (OSError, sqlite3.Error, TypeError, ValueError, RecursionError, TimeoutError, KeyError) as error:
        raise ScalarSnapshotError("scalar exposure snapshot refused") from error


def ReadScalar(exclusion):
    from CompareScalarTraining import read_seal, scalar_sources
    from InspectExposureBackup import pinned_database

    Require(isinstance(exclusion, ScalarExclusion) and exclusion.database.is_absolute()
            and exclusion.seal.is_absolute(), "invalid scalar exclusion")
    seal = read_seal(exclusion.seal, exclusion.seal_sha256)
    with pinned_database(exclusion.database, exclusion.database_sha256, monotonic() + 60) as database:
        sources = frozenset(scalar_sources(database, seal))
    Require(read_seal(exclusion.seal, exclusion.seal_sha256) == seal, "scalar seal changed")
    return sources


# the bundle digest alone cannot identify an exposed edit or variant
def DeclaredSaves(row):
    from CompareScalarTraining import digest as IsDigest

    run, identity, sample, history = row
    capture = Result(run / "Store", history["jobs"][0], "capture.catalogue.solidworks.batch")
    records = capture["result"]["records"]
    proof = records["cases"][identity]
    key = digest(proof["case"])[:16]
    Require(capture["session_version"] == 1 and records["application"] == "solidworks"
            and proof["native_verified"] is True and proof["verification_mode"] == "fresh_process"
            and identity == "solidworks:" + key and sample["case"] == dict(proof["case"], id=key),
            "wrong native proof")
    role = proof["bundle_artifact"]
    Require(fullmatch(r"bundle\.(0|[1-9][0-9]*)", role), "invalid native bundle role")
    descriptor = capture["output_artifacts"][role]
    Require(IsDigest(descriptor["sha256"]) and type(descriptor["size_bytes"]) is int
            and 0 < descriptor["size_bytes"] <= 256 * 1024 * 1024, "invalid native bundle descriptor")
    members = proof["archives"]
    Require(isinstance(members, dict) and 3 <= len(members) <= 48
            and members == records["bundles"][role], "native archive roster mismatch")
    from OperationFields import RetainedMeasurements
    measurements, _, _, _ = RetainedMeasurements(run, proof, digest(proof["case"]))
    saved = measurements["saves"]
    Require(isinstance(saved, list) and len(saved) == len(members)
            and {entry["file"]: entry["sha256"] for entry in saved}
            == {name: member["sha256"] for name, member in members.items()},
            "scalar archive list differs from checkpoint")
    saves, total = set(), 0
    for name, member in members.items():
        Require(name not in ("", ".", "..") and PurePosixPath(name).name == name and "\\" not in name
                and isinstance(member, dict) and set(member) == {"sha256", "size_bytes"}
                and IsDigest(member["sha256"]) and type(member["size_bytes"]) is int
                and 0 <= member["size_bytes"] <= 64 * 1024 * 1024, "invalid native archive member")
        saves.add(member["sha256"])
        total += member["size_bytes"]
    Require(len(saves) == len(members) and total <= descriptor["size_bytes"], "invalid native save roster")
    return saves


# consumed validation evidence cannot become unseen again after failure or refitting
def VerifyRules(store, baseline, snapshot, workspace, *, scalar_exclusion: ScalarExclusion | None = None):
    record = store.Frozen(baseline)
    CheckScalarBinding(record, scalar_exclusion)
    Require(not any(slot.startswith("@projection/") for slot in record["registry"]["rules"]),
            "reserved projection slot")
    settings = CheckFrozen(record)
    CheckTraining(store.db, record)
    readers = {str(Path(Load(Path(record["supervisor"]).parent / spec["config"])["reader"]).resolve())
               for name, spec in settings["workers"].items()
               if name in {r["worker"] for r in record["registry"]["rules"].values()}}
    Require(len(readers) == 1, "mixed verifier sdk")
    sys.path.insert(0, str(Path(readers.pop()) / "src"))
    raw = ReadBytes(snapshot)
    groups, _, source_pins = Candidates(json.loads(raw), None)
    rows = [r for group in groups.values() for r in group]
    excluded = CheckScalar(scalar_exclusion) if scalar_exclusion is not None else None
    report = dict(observation_version=OBSERVATION_VERSION, reader_revision=record["reader_revision"],
                  baseline=baseline, snapshot=str(snapshot.resolve(strict=True)),
                  snapshot_sha256=sha256(raw).hexdigest(), source_pins=source_pins,
                  qualified={}, held={}, native_acceptance="not_established")
    cache, owners, markers = {}, [], []
    for slot, item in record["registry"]["rules"].items():
        worker = item["worker"]
        reason = record["held"].get(worker) or store.Refusal(baseline, slot)
        if reason:
            report["held"][slot] = dict(reason=reason)
            continue
        recipe = slot.removeprefix("switch/")
        checked, overlaps, failures = [], 0, []
        for row in rows:
            if row[2]["case"]["recipe"] != recipe:
                continue
            owner = digest(dict(baseline=baseline, slot=slot, source=list(SourceKey(row))))
            initial = [*sorted(ControlTokens(row[2]["case"])), "source:" + digest(list(SourceKey(row)))]
            if excluded is not None:
                saves = DeclaredSaves(row)
                Require(CheckScalar(scalar_exclusion) == excluded, "scalar exclusions changed")
                if not excluded.isdisjoint(saves):
                    overlaps += 1
                    continue
            marker = ClaimProjection(store, baseline, worker, initial, owner)
            if marker is None:
                overlaps += 1
                continue
            try:
                owners.append((worker, initial, owner))
                key = tuple(SourceKey(row))
                if key not in cache:
                    cache[key] = CaseEvidence(row, provenance=True)
                case = cache[key]
                if excluded is not None and saves != {s["source"] for s in case["samples"]}:
                    raise RuntimeError("scalar archive roster changed")
                if store.Reserve(worker, case["tokens"], owner):
                    overlaps += 1
                    continue
                owners.append((worker, case["tokens"], owner))
                with TemporaryDirectory(dir=workspace) as directory:
                    proof = CompareCase(record, slot, case, Path(directory), provenance=True)
                checked.append(proof)
                markers.append(marker)
            except (OSError, ValueError, KeyError, TypeError, subprocess.SubprocessError) as error:
                failures.append(dict(source=list(SourceKey(row)), reason=str(error)))
                store.Refuse(baseline, slot, "native comparison failed: " + str(error))
        if failures or len(checked) < 2:
            report["held"][slot] = dict(reason="native comparison failed" if failures else
                                        "new disjoint native validation cases required",
                                        compared=checked, failures=failures, exposed_cases=overlaps,
                                        required_cases=2)
        else:
            report["qualified"][slot] = dict(item, evidence=checked)
    CheckFrozen(record)
    Require(ReadBytes(snapshot) == raw, "validation snapshot changed")
    _, _, final_pins = Candidates(json.loads(raw), None)
    Require(source_pins == final_pins, "validation results changed")
    if scalar_exclusion is not None:
        report["scalar_exclusions"] = ScalarPins(scalar_exclusion)
    report["status"] = "held" if report["held"] else "qualified"
    CompleteProjections(store, record, baseline, owners, markers, report, scalar_exclusion=scalar_exclusion)
    return report
