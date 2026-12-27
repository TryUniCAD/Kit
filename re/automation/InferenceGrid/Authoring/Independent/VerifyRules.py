# SPDX-License-Identifier: LicenseRef-PolyForm-Strict-1.0.0
# SPDX-FileCopyrightText: Copyright (c) 2026 Odin Glynn-Martin, Stephen Harcourt, James Harcourt
#
# This SPDX license identifier and copyright notice must not be
# removed, altered, or obscured. Doing so is a material breach of
# the PolyForm Strict License 1.0.0 and voids all licenses granted
# to you under it immediately and permanently.

from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

from CaseEvidence import CaseEvidence, CaseToken, ControlTokens, CompareNative
from CycleContext import Load
from OperationFields import Require
from ReplayRetained import Candidates, ReadBytes, SourceKey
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
def CheckQualification(db, report, slot):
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
    CheckTraining(db, record)
    owners = {digest(dict(baseline=baseline, slot=slot, source=evidence["source"]))
              for evidence in report["qualified"][slot]["evidence"]}
    Require(len(owners) >= 2 and all(state("@projection/" + owner) == ("complete",) for owner in owners),
            "incomplete projection history")


# keep the write transaction short while sealing only successfully compared evidence
def CompleteProjections(store, record, baseline, owners, markers, report):
    db = store.db
    seal = ReportMarker(report)
    db.execute("BEGIN IMMEDIATE")
    try:
        CheckTraining(db, record)
        for slot in report["qualified"]:
            Require(store.Refusal(baseline, slot) is None, "validation slot was refused during comparison")
        for worker, tokens, owner in owners:
            store.CheckOwner(worker, tokens, owner)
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


# consumed validation evidence cannot become unseen again after failure or refitting
def VerifyRules(store, baseline, snapshot, workspace):
    record = store.Frozen(baseline)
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
    report["status"] = "held" if report["held"] else "qualified"
    CompleteProjections(store, record, baseline, owners, markers, report)
    return report
