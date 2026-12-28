# SPDX-License-Identifier: LicenseRef-PolyForm-Strict-1.0.0
# SPDX-FileCopyrightText: Copyright (c) 2026 Odin Glynn-Martin, Stephen Harcourt, James Harcourt
#
# This SPDX license identifier and copyright notice must not be
# removed, altered, or obscured. Doing so is a material breach of
# the PolyForm Strict License 1.0.0 and voids all licenses granted
# to you under it immediately and permanently.

from functools import partial
from hashlib import sha256
import json
from pathlib import Path
import sys

from CaseEvidence import ControlTokens
from OperationFields import Require
from ReplayRetained import Candidates, ReadBytes
from ResearchRules import Index
from RetainedCycle import Checkpoints, Clean
from RuleRoster import RuleRoster
from TrainingTokens import TrainingTokens
from TrainingInventory import CheckTraining, CumulativeTraining, TrainingPin


# every consulted input is pinned so mutable rosters cannot change the freeze
def Pinned(path, pins):
    path = path.resolve(strict=True)
    raw = ReadBytes(path)
    identity = sha256(raw).hexdigest()
    Require(pins.setdefault(str(path), identity) == identity, f"freeze input changed: {path}")
    return json.loads(raw)


# worker exposure includes planned cases and external experiments even when they failed
def WorkerExposure(config, worker, settings, read, pins, cache, membership=None):
    spec = settings["workers"][worker]
    config_path = config.parent / spec["config"]
    worker_config = read(config_path)
    config_pin = pins[str(config_path.resolve())] if membership is None else membership.Pin(config_path)
    Require(config_pin == spec["config_sha256"], "worker configuration changed")
    Clean(Path(spec["root"]), spec["revision"])
    guard = config.parent
    snapshot = read(guard / "Status.json")
    fields = read(guard / "FieldCycle.json")
    tokens = set()
    for cohort in snapshot["cohorts"]:
        path = Path(cohort["run"]) / "AuthoringPlan.json"
        plan = read(path)
        plan_pin = pins[str(path.resolve())] if membership is None else membership.Pin(path)
        Require(plan_pin == cohort["hashes"]["AuthoringPlan.json"], "changed authoring plan")
        for sample in plan["samples"].values():
            if sample["application"] == "solidworks":
                tokens.update(ControlTokens(sample["case"]))
    if membership is None:
        groups, _, sources = Candidates(snapshot, None)
        for cohort in snapshot["cohorts"]:
            path = Path(cohort["run"]) / "CatalogueResult.json"
            if path.exists():
                read(path)
                Require(pins[str(path.resolve())] == sources[path.parent.name], "catalogue changed during freeze")
    else:
        groups, _, _ = membership.Candidates(snapshot)
    for rows in groups.values():
        for row in rows:
            identity = tuple(job["result"] for job in row[3]["jobs"]) + (row[1],)
            if membership is not None:
                identity = (row[0], *identity)
            if identity not in cache:
                run = str(row[0])
                if run not in cache:
                    checkpoints = Checkpoints if membership is None else membership.Checkpoints
                    cache[run] = checkpoints(row[0])
                training = TrainingTokens if membership is None else membership.Tokens
                cache[identity] = training(row, cache[run])
                if sum(isinstance(k, tuple) for k in cache) % 100 == 0:
                    print(f"inventoried {sum(isinstance(k, tuple) for k in cache)} native cases",
                          file=sys.stderr, flush=True)
            tokens.update(cache[identity])
    roots = {Path(fields["output"]), Path(worker_config["output"])}
    for key in ("prior_challenges", "experiments"):
        if key in worker_config:
            roots.add(Path(worker_config[key]))
    roots.update(Path(p) for p in worker_config.get("controls", []))
    roots.update(Path(p).parent for p in worker_config.get("inputs", {}).values())
    return tokens, roots


# challenge reports remain exposure even when no rule accepted their measurements
def ReportExposure(roots, read, custody_reports=None, read_archive=None):
    from convert.adapters.solidworks import SldprtArchive

    tokens, manifests = set(), {}
    for root in sorted(roots):
        if custody_reports is None:
            Require(root.is_dir(), "missing worker exposure directory")
            paths = sorted(root.rglob("Report.json"))
            manifests[str(root)] = [str(p.resolve(strict=True)) for p in paths]
        else:
            paths = custody_reports[root]
            manifests[str(root)] = list(map(str, paths))
        for path in paths:
            report = read(path)
            Require("case" in report, "unclassified worker report exposure")
            tokens.update(ControlTokens(report["case"]))
            for archive in report.get("archives", []):
                source = Path(archive["path"])
                if read_archive is None:
                    raw = ReadBytes(source.resolve(strict=True))
                else:
                    raw = read_archive(source, identity=archive["sha256"])
                Require(sha256(raw).hexdigest() == archive["sha256"], "changed exposed archive")
                tokens.add("archive:" + archive["sha256"])
                streams = SldprtArchive.from_bytes(raw).streams
                if "Contents/Config-0-ResolvedFeatures" in streams:
                    tokens.add("resolved:" + sha256(streams["Contents/Config-0-ResolvedFeatures"]).hexdigest())
    return tokens, manifests


# legacy holdout counts never establish an independent baseline on their own
def TrainingInputs(config, custody):
    config = config.resolve(strict=True)
    pins = {}
    membership = None
    read = partial(Pinned, pins=pins)
    index = Index
    roster = RuleRoster
    if custody is not None:
        from FreezeMembership import FreezeMembership

        Require(config == custody["selection"],
                "freeze selection differs from the training custody precheck")
        membership = FreezeMembership(custody, pins)
        read, index, roster = membership.Json, membership.Index, membership.RuleRoster
    gate = {str(p.resolve(strict=True)): sha256(ReadBytes(p)).hexdigest()
            for p in Path(__file__).parent.glob("*.py")}
    automation = Path(__file__).resolve().parents[3]
    dependencies = [*(automation / "CaptureTools/Catalogue").rglob("*.py"),
                    *(automation / "NativeAcceptance").glob("*.py"),
                    *Path(__file__).parent.parent.glob("*.py"),
                    automation / "FeatureRecipeSpecs.json", automation / "Records.py"]
    gate.update({str(p.resolve(strict=True)): sha256(ReadBytes(p)).hexdigest()
                 for p in dependencies})
    selection = read(config)
    supervisor = Path(selection["supervisor"])
    if membership is None:
        supervisor = supervisor.resolve(strict=True)
    settings = read(supervisor)
    if custody is not None:
        snapshot = read(supervisor.parent / "Status.json")
        cohorts = [(Path(row["run"]), row["hashes"]["AuthoringPlan.json"]) for row in snapshot["cohorts"]]
        Require(len(cohorts) == len(custody["cohorts"]) and dict(cohorts) == custody["cohorts"],
                "actual freeze cohorts differ from training custody scope")
        read(supervisor.parent / "FieldCycle.json")
        membership.CheckReceipts(settings)
        for spec in settings["workers"].values():
            membership.CheckWorkerInputs(spec)
    registry = index(settings, supervisor.parent)
    workers = {r["worker"] for r in registry["rules"].values()}
    Require(workers and set(selection["exposure_roots"]) == workers,
            "every registered worker needs an exposure roster")
    if custody is not None:
        Require(workers == set(custody["summary"]["workers"]),
                "actual freeze workers differ from training custody scope")
    fields = roster(settings, registry)
    runner = Path(selection["runner"]).resolve(strict=True)
    Clean(runner, settings["revision"])
    for name, spec in settings["workers"].items():
        for key in ("progress", "parent"):
            if key in spec and Path(spec[key]).exists():
                read(Path(spec[key]))
        folder = Path(spec["receipts"])
        if name in workers:
            receipts = set(folder.glob("*.json")) if membership is None else custody["receipts"][name]
            for path in sorted(receipts):
                read(path)
    reader = None
    for worker in workers:
        worker_config = read(supervisor.parent / settings["workers"][worker]["config"])
        root = Path(worker_config["reader"]).resolve(strict=True)
        Require(reader is None or reader == root, "independent verification requires one pinned sdk")
        reader = root
        Clean(root, worker_config["pins"]["reader"])
    Require(reader is not None, "no learned rules to freeze")
    sys.path.insert(0, str(reader / "src"))
    import convert
    Require(Path(convert.__file__).resolve().is_relative_to(reader / "src"), "wrong verifier sdk")
    exposures, held, cache, manifests = {}, {}, {}, {}
    for worker in sorted(workers):
        print("freezing exposure: " + worker, file=sys.stderr, flush=True)
        try:
            tokens, roots = WorkerExposure(supervisor, worker, settings, read, pins, cache, membership)
            if membership is None:
                roots.update(Path(p).resolve(strict=True) for p in selection["exposure_roots"][worker])
                report_tokens, reports = ReportExposure(roots, read)
            else:
                roots.update(Path(p) for p in selection["exposure_roots"][worker])
                report_tokens, reports = ReportExposure(roots, read, membership.Reports(worker, roots),
                                                        membership.Archive)
            tokens.update(report_tokens)
            manifests.update(reports)
            exposures[worker] = sorted(tokens)
            print(f"frozen {worker}: {len(tokens)} identities", file=sys.stderr, flush=True)
        except (OSError, ValueError, KeyError, TypeError) as error:
            if membership is not None:
                raise ValueError(f"incomplete training custody for {worker}: {error}") from error
            held[worker] = "incomplete worker exposure: " + str(error)
    Require(index(settings, supervisor.parent) == registry, "registry changed during freeze")
    if membership is None:
        for path, expected in pins.items():
            Require(sha256(ReadBytes(Path(path))).hexdigest() == expected, "freeze input changed")
    for path, expected in gate.items():
        Require(sha256(ReadBytes(Path(path))).hexdigest() == expected, "freeze input changed")
    if membership is not None:
        membership.Finish(settings)
    record = dict(control_exposure_version=2, registry=registry, fields=fields, gate=gate,
                  supervisor=str(supervisor), runner=str(runner),
                  reader=str(reader), reader_revision=worker_config["pins"]["reader"],
                  manifests=manifests, pins=pins, held=held,
                  native_acceptance="not_established")
    if custody is not None:
        from TrainingCustodyReplay import PersistTrainingCustody
        PersistTrainingCustody(record, custody)
    return record, exposures


def PreviewTraining(db, record, proposed):
    Require("training_custody" in record and not record["held"], "incomplete training preview")
    exposures = CumulativeTraining(db, proposed)
    existing = added = displaced = 0
    for worker, tokens in exposures.items():
        owners = dict(db.execute("SELECT token, owner FROM exposure WHERE worker=?", (worker,)))
        for token in tokens:
            if token not in owners:
                added += 1
            elif owners[token] == "training":
                existing += 1
            else:
                displaced += 1
    return dict(status="held", preview=True, baseline=None, workers=len(exposures),
                existing=existing, added=added, displaced=displaced,
                training_growth=added + displaced, freeze_committed=False,
                eligibility="not_assessed", capture_authorized=False, native_acceptance="not_established")


def FreezeRules(config, store, *, custody=None):
    record, proposed = TrainingInputs(config, custody)
    exposures = CumulativeTraining(store.db, proposed)
    record["exposures"] = {worker: TrainingPin(tokens) for worker, tokens in exposures.items()}
    baseline = store.Freeze(record, exposures)
    CheckTraining(store.db, record)
    result = dict(baseline=baseline, rules=record["registry"]["rules"], held=record["held"], status="held",
                  reason="new disjoint native validation cases required", native_acceptance="not_established")
    if custody is not None:
        result["training_custody"] = record["training_custody"]
    return result
