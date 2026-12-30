from hashlib import sha256
import json
import os
from pathlib import Path
import stat
import sys
import time
from types import ModuleType


ROOT = Path(__file__).resolve().parents[4]
OPERATOR = "re/automation/CaptureTools/PairedCaptures/WindowsSource.py"
IDENTITY = "re/automation/ApplicationWorkers/WindowsIdentity.py"
PROBE = "re/automation/PairedCaptures/FusionFreshProcess.py"


def bounded(path, limit, seal=None):
    info = path.lstat()
    if (
        path.resolve(strict=True) != path
        or not stat.S_ISREG(info.st_mode)
        or getattr(info, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT
        or not 0 < info.st_size <= limit
    ):
        raise ValueError(f"Expected a bounded ordinary input: {path.name}")
    with path.open("rb") as stream:
        if not os.path.samestat(info, os.fstat(stream.fileno())):
            raise ValueError("File identity changed during capture")
        raw = stream.read(limit + 1)
    if len(raw) != info.st_size or (seal is not None and sha256(raw).hexdigest() != seal):
        raise ValueError(f"Changed operator input: {path.name}")
    return raw


def pinned_module(relative, pin):
    path = ROOT / relative
    source = bounded(path, 1024 * 1024, pin["sha256"])
    if pin["path"] != relative or len(source) != pin["size_bytes"]:
        raise ValueError(f"Changed operator dependency: {relative}")
    module = ModuleType(path.stem)
    module.__file__ = str(path)
    exec(compile(source, str(path), "exec"), vars(module))
    return module


def observe_cut(probe, helper, document):
    design = helper["design_of"](document)
    root = design.rootComponent
    timeline = design.timeline
    sketch = root.sketches.itemByName("CutSketch")
    extrusions = root.features.extrudeFeatures
    boss = extrusions.itemByName("BlindBoss")
    cuts = [item for name in ("BlindCut", "ThroughAllCut") if (item := extrusions.itemByName(name))]
    operations = helper["adsk"].fusion.FeatureOperations
    if (
        sketch is None
        or boss is None
        or len(cuts) != 1
        or timeline.markerPosition != timeline.count
        or boss.operation != operations.NewBodyFeatureOperation
        or cuts[0].operation != operations.CutFeatureOperation
        or not boss.timelineObject.index < sketch.timelineObject.index < cuts[0].timelineObject.index
    ):
        raise ValueError("P04 requires the ordered boss, face sketch and cut")
    cut = cuts[0]
    support = probe.measure_at_marker(
        timeline, sketch.timelineObject, True, lambda: probe.cut_support(helper, design, sketch, boss)
    )
    participants = probe.measure_at_marker(
        timeline, cut.timelineObject, True, lambda: probe.cut_participants(design, cut, boss)
    )
    if (
        support["status"] != "verified"
        or support["marker"] != 2
        or participants["status"] != "verified"
        or participants["marker"] != 3
    ):
        raise ValueError("Unresolved P04 support or cut participant")
    return {
        "scope": "after_normal_recompute",
        "support_before_sketch": support,
        "participants_before_cut": participants,
    }


def observe(probe, helper, app, owned, recipe, reading, folder, archive=None, baseline=True, save=None):
    key = recipe["id"]
    if app.documents.count or owned:
        raise ValueError("The previous document is still open")
    if archive is None:
        document = helper["BUILDERS"][key](app, {"basis": helper["BASE_PLANE"][key]})
        probe.recompute(helper, document, reading, key)
    else:
        source, pin = archive
        document = probe.read_archive(helper, app, source, pin, owned, reading)
    if baseline:
        probe.check_baseline(helper, recipe, reading)
    if key == "P04":
        reading["cut_reference_evidence"] = observe_cut(probe, helper, document)
    exported = None
    if save:
        exported = probe.save_archive(helper, document, folder, f"{key}-fusion-fresh-baseline-{save}.f3d")
    helper["close"](document, owned)
    return exported


def capture(app, directory, plan_digest, expected_build, first_digest=None):
    if sys.platform != "win32" or app.documents.count or not expected_build or app.version != expected_build:
        raise ValueError("An exclusive, empty session of the expected Windows Fusion build is required")
    directory = Path(directory)
    if not directory.is_absolute() or directory.resolve() != directory or directory.is_relative_to(ROOT):
        raise ValueError("The capture must stay in the private operator directory")
    if not isinstance(plan_digest, str):
        raise ValueError("An independently recorded plan digest is required")
    plan = json.loads(bounded(directory / "plan.json", 1024 * 1024, plan_digest))
    pins = plan["pins"]
    probe = pinned_module(PROBE, pins["tool"])
    identity = pinned_module(IDENTITY, plan["windows"]["identity"])
    probe.checked_bytes(ROOT / OPERATOR, plan["windows"]["operator"])
    started = identity.process_start(os.getpid())
    ticks = int(started.removeprefix("windows:"))
    phase = "b" if first_digest is not None else "a"
    if (
        plan["schema"] != 1
        or plan["recipes"] != ["P01", "P02", "P03", "P04"]
        or plan["recipes"] != list(probe.RECIPES)
        or set(plan["existing"]) != set(probe.RECIPES)
    ):
        raise ValueError("The Windows replay requires P01 through P04")
    if phase == "b":
        first_dir = directory / "phase-a"
        first = json.loads(bounded(first_dir / "measurements.json", 32 * 1024 * 1024, first_digest))
        old = first["process"]
        if (
            json.loads(bounded(first_dir / "receipt.json", 65536))
            != {
                "schema": 1,
                "phase": "a",
                "status": "complete",
                "plan_sha256": plan_digest,
                "measurements_sha256": first_digest,
            }
            or first["plan_sha256"] != plan_digest
            or first["status"] != "complete"
            or first["errors"]
            or first["windows"] != plan["windows"]
            or first["pins"] != pins
            or first["source_revision"] != plan["source_revision"]
            or first["phase"] != "a"
            or first["fusion_version"] != app.version
            or old["pid"] == os.getpid()
            or identity.process_start(old["pid"]) is not None
            or (ticks - 116444736000000000) / 10000000 < first["ended_unix_seconds"]
        ):
            raise ValueError("Phase B requires a verified same-build restart after Phase A")
    spec = json.loads(probe.checked_bytes(ROOT / probe.SPEC, pins["specification"]))
    recipes = {item["id"]: item for item in spec["recipes"] if item["id"] in probe.RECIPES}
    helper = probe.load_helper(pins["helper"], pins["bindings"])
    folder = directory / f"phase-{phase}"
    folder.mkdir()
    report = {
        "schema": 1,
        "phase": phase,
        "plan_sha256": plan_digest,
        "source_revision": plan["source_revision"],
        "fusion_version": app.version,
        "process": {
            "pid": os.getpid(),
            "started": started,
            "start_unix_seconds": ticks // 10000000 - 11644473600,
        },
        "started_unix_seconds": time.time(),
        "previous_measurements_sha256": first_digest,
        "pins": pins,
        "windows": plan["windows"],
        "errors": [],
        "captures": {},
        "authoring_recipe_sha256": {k: probe.digest(helper["canonical"](recipes[k])) for k in probe.RECIPES},
        "configuration": "none",
        "claim": "supplemental source evidence",
        "basis": {k: helper["BASES"][helper["BASE_PLANE"][k]] for k in probe.RECIPES},
    }
    owned = []

    def owned_design(application):
        adsk = helper["adsk"]
        document = application.documents.add(adsk.core.DocumentTypes.FusionDesignDocumentType)
        if document is None:
            raise ValueError("Fusion did not create an owned document")
        owned.append(document)
        design = helper["design_of"](document)
        design.designType = adsk.fusion.DesignTypes.ParametricDesignType
        design.fusionUnitsManager.distanceDisplayUnits = adsk.fusion.DistanceUnits.MillimeterDistanceUnits
        return document, design, design.rootComponent

    helper["new_design"] = owned_design
    try:
        probe.measure_control(helper, app, pins["control"], owned, report, "healthy_control_before")
        for key in probe.RECIPES:
            recipe = recipes[key]
            row = report["captures"][key] = {}
            history = plan["existing"][key]
            for field in ("receipt", "measurements"):
                probe.checked_bytes(ROOT / history[field]["path"], history[field])
            if phase == "a":
                row["save_a"] = observe(probe, helper, app, owned, recipe, row, folder, save="a")
                continue
            saved = first["captures"][key]["save_a"]
            source = first_dir / f"{key}-fusion-fresh-baseline-a.f3d"
            if saved["file"] != source.name:
                raise ValueError("Phase A archive identity changed")
            row["fresh_reopen_a"] = {}
            row["save_b"] = observe(
                probe, helper, app, owned, recipe, row["fresh_reopen_a"], folder, (source, saved), save="b"
            )
            row["repeat_readback_b"] = {}
            observe(
                probe,
                helper,
                app,
                owned,
                recipe,
                row["repeat_readback_b"],
                folder,
                (folder / row["save_b"]["file"], row["save_b"]),
            )
            row["existing_source_receipt"] = history["receipt"]
            row["existing_source_measurements"] = history["measurements"]
            row["existing_variant_readbacks"] = {}
            for name, pin in history["archives"].items():
                reading = row[f"existing_readback_{name}"] = {}
                observe(probe, helper, app, owned, recipe, reading, folder, (ROOT / pin["path"], pin))
            for name, pin in sorted(history["variants"].items()):
                reading = row["existing_variant_readbacks"][name] = {}
                observe(
                    probe, helper, app, owned, recipe, reading, folder, (ROOT / pin["path"], pin), baseline=False
                )
        probe.measure_control(helper, app, pins["control"], owned, report, "healthy_control_after")
        if app.documents.count or identity.process_start(os.getpid()) != started:
            raise ValueError("The original empty session was not restored")
    except Exception as error:
        report["errors"].append(f"{type(error).__name__}: {error}"[:1024])
        raise
    finally:
        for document in list(owned):
            try:
                helper["close"](document, owned)
            except Exception as error:
                report["errors"].append(f"Failed to close an owned document: {type(error).__name__}")
        if sys.exc_info()[0] is not None and not report["errors"]:
            report["errors"].append("Interrupted capture")
        report["ended_unix_seconds"] = time.time()
        report["status"] = "failed" if report["errors"] else "complete"
        seal = probe.write_json(folder / "measurements.json", report)
        receipt = {
            "schema": 1,
            "phase": phase,
            "status": report["status"],
            "plan_sha256": plan_digest,
            "measurements_sha256": seal,
        }
        probe.write_json(folder / "receipt.json", receipt)
    if report["errors"]:
        raise ValueError("Failed to restore the exclusive session")
    return {**receipt, "process": report["process"], "build": app.version}
