import argparse
from hashlib import sha256
import math
from pathlib import Path
import re
import subprocess
import sys

from CaptureHistory import CONTRACT, bind_inputs, read_contract
from Corpus import git
import PairedCaptureIntake as captures
from PairedEvidenceManifest import ROOT, directory, read_sealed, MAX_RECORD
from PairedCaptures import FusionFreshProcess as probe
from PairedCaptures.FusionBindings import CONSTRAINT_TARGETS, CURVE_POINTS, DIMENSION_TARGETS

sys.path.insert(0, str(ROOT / "re/automation/CaptureTools"))
from PairedCaptures.FusionRunEvidence import CheckPlan, ReadRecord, VerifyFusionRun
from PairedCaptures.FusionRunReadbacks import CountBindings
from PairedCaptures.WindowsSource import IDENTITY, OPERATOR


def original_sources(root, revision, lineage):
    contract = read_contract(CONTRACT)
    if lineage != contract["source_revision"] or probe.RECIPES != ("P01", "P02", "P03", "P04"):
        raise ValueError("Windows evidence has a different lineage authority")
    read_sealed(
        CONTRACT,
        sha256(git(root, "show", f"{revision}:re/automation/CaptureLineage.json")).hexdigest(),
        65536,
    )
    binding = bind_inputs(root, revision, lineage, contract["input_tree_sha256"])
    snapshot = captures.GitSnapshot(root)
    specification = snapshot.document(lineage, captures.SPECIFICATIONS)
    digest = sha256(snapshot.blob(lineage, captures.SPECIFICATIONS)).hexdigest()
    recipes = captures.recipe_roster(specification)
    paths = captures.capture_receipts(snapshot.tree(lineage), recipes)
    selected = [
        captures.inspect_capture(snapshot, lineage, paths[key, app], recipes[key], app, specification, digest)
        for key in probe.RECIPES
        for app in captures.APPLICATIONS
    ]
    for commit in (lineage, revision):
        if captures.protect_aliases(
            selected, snapshot.tree(commit), snapshot.document(commit, captures.HISTORICAL_CORPUS)
        ):
            raise ValueError("Paired source is quarantined")
    return snapshot, {
        "source_revision": revision,
        "captures": selected,
        "historical_lineage": binding,
        "specifications_sha256": digest,
    }


def operator_plan(snapshot, history):
    revision = history["source_revision"]

    def pin(name):
        raw = snapshot.blob(revision, name)
        return {"path": name, "size_bytes": len(raw), "sha256": sha256(raw).hexdigest()}

    existing = {}
    for row in history["captures"]:
        if row["application"] != "fusion":
            continue
        record = {key: pin(row[key]["path"]) for key in ("receipt", "measurements")}
        record.update(archives={}, variants={})
        for item in row["native_files"]:
            name = item["path"]
            if item["variant"] in ("baseline-a", "baseline-b"):
                record["archives"][item["variant"][-1]] = pin(name)
            else:
                record["variants"][name.rsplit("/", 1)[1]] = pin(name)
        existing[row["recipe_id"]] = record
    names = {
        "tool": probe.TOOL,
        "helper": probe.HELPER,
        "bindings": probe.BINDINGS,
        "specification": probe.SPEC,
        "control": probe.CONTROL,
    }
    plan = {
        "schema": 1,
        "source_revision": revision,
        "recipes": list(probe.RECIPES),
        "pins": {key: pin(path.as_posix()) for key, path in names.items()},
        "existing": existing,
        "windows": {"operator": pin(OPERATOR), "identity": pin(IDENTITY)},
        "lineage_revision": history["historical_lineage"]["lineage_revision"],
    }
    CheckPlan(snapshot, revision, plan, history["captures"], history["specifications_sha256"])
    return plan


def prepare(folder):
    if ".." in folder.parts:
        raise ValueError("Choose a private output without parent traversal")
    parent = directory(folder.parent)
    folder = parent / folder.name
    if folder.is_relative_to(ROOT) or folder.exists() or folder.is_symlink():
        raise ValueError("Choose a new private directory outside the checkout")
    revision = git(ROOT, "rev-parse", "HEAD").decode().strip()
    lineage = read_contract(CONTRACT)["source_revision"]
    snapshot, history = original_sources(ROOT, revision, lineage)
    plan = operator_plan(snapshot, history)
    pins = [*plan["windows"].values(), *plan["pins"].values()]
    for row in plan["existing"].values():
        pins.extend(
            (row["receipt"], row["measurements"], *row["archives"].values(), *row["variants"].values())
        )
    for pin in pins:
        read_sealed(ROOT / pin["path"], pin["sha256"], MAX_RECORD)
    folder.mkdir(mode=0o700)
    return {
        "plan_sha256": probe.write_json(folder / "plan.json", plan),
        "source_revision": revision,
        "lineage_revision": lineage,
        "operator_sha256": plan["windows"]["operator"]["sha256"],
        "verified_inputs": len(pins),
    }


def check_sketch(sketch):
    bindings = sketch["bindings"]
    points = bindings["points"]
    curves = bindings["curves"]
    count = sketch["point_count"]
    if type(count) is not int or count < 0 or count > len(points):
        raise ValueError("Invalid Fusion point count")
    point_ids = [f"point:{i}" for i in range(count)]
    if len(points) == len(point_ids) + 1 and points[-1]["is_origin"] is True:
        point_ids.append("point:origin")
    if (
        bindings["schema"] != 1
        or [row["id"] for row in points] != point_ids
        or sum(row["is_origin"] is True for row in points) != 1
        or not curves
        or len(curves) != len(sketch["curves"])
    ):
        raise ValueError("Incomplete Fusion sketch entities")
    entities = {row["id"]: row for row in points}
    for index, (curve, measured) in enumerate(zip(curves, sketch["curves"], strict=True)):
        kind = measured["type"]
        slots = CURVE_POINTS.get(kind)
        if (
            curve["id"] != f"curve:{index}"
            or measured["index"] != index
            or curve["type"].rsplit("::", 1)[-1] != kind
            or not slots
            or set(curve["points"]) != set(slots)
        ):
            raise ValueError("Fusion sketch curve inventory differs")
        for slot in slots:
            target = curve["points"][slot]
            (point,) = target["entity_ids"]
            location = measured[slot.removesuffix("SketchPoint") + "_world_mm"]
            if (
                target["status"] != "resolved"
                or point not in entities
                or not point.startswith("point:")
                or len(location) != 3
                or not math.dist(entities[point]["world_mm"], location) <= 1e-6
            ):
                raise ValueError("Fusion curve endpoint differs from its measured sketch point")
        entities[curve["id"]] = curve
    for role, targets in (("constraint", CONSTRAINT_TARGETS), ("dimension", DIMENSION_TARGETS)):
        measured = sketch[role + "s"]
        if not measured or CountBindings(bindings, role, targets, entities) != (len(measured), 0):
            raise ValueError("Incomplete Fusion " + role + " bindings")
        for item, observed in zip(bindings[role + "s"], measured, strict=True):
            if item["type"].rsplit("::", 1)[-1] != observed["type"]:
                raise ValueError("Fusion binding type differs from its measurement")
            for entry in item["targets"].values():
                if entities[entry["entity_ids"][0]]["type"] != entry["type"]:
                    raise ValueError("Fusion binding target type differs")
            if role == "dimension" and any(
                item[key] != observed[key] for key in ("parameter", "driving", "expression")
            ):
                raise ValueError("Fusion dimension binding differs from its parameter")


def verify(root, folder, seal, source, lineage):
    plan, plan_digest = ReadRecord(folder, "plan.json")
    snapshot, history = original_sources(root, source, lineage)
    if plan != operator_plan(snapshot, history):
        raise ValueError("Windows source, lineage, tool or four-recipe roster changed")
    windows = plan["windows"]
    result = VerifyFusionRun(snapshot, history, folder, seal)
    if result["plan_sha256"] != plan_digest:
        raise ValueError("Fusion plan changed during verification")
    previous_end = None
    for phase in ("a", "b"):
        report, digest = ReadRecord(folder, f"phase-{phase}/measurements.json")
        process = report["process"]
        match = re.fullmatch(r"windows:([1-9][0-9]{0,19})", process["started"])
        if (
            not match
            or report["windows"] != windows
            or digest != result[f"phase_{phase}_measurements_sha256"]
        ):
            raise ValueError("Missing or changed Windows process evidence")
        ticks = int(match[1]) - 116444736000000000
        if (
            process["pid"] > 0xFFFFFFFF
            or ticks // 10000000 != process["start_unix_seconds"]
            or ticks / 10000000 > report["started_unix_seconds"]
            or (previous_end is not None and ticks / 10000000 < previous_end)
        ):
            raise ValueError("Fusion process times disagree with the observed Windows restart")
        previous_end = report["ended_unix_seconds"]
        for recipe, row in report["captures"].items():
            readings = (
                [row]
                if phase == "a"
                else [
                    row["fresh_reopen_a"],
                    row["repeat_readback_b"],
                    row["existing_readback_a"],
                    row["existing_readback_b"],
                    *row["existing_variant_readbacks"].values(),
                ]
            )
            for reading in readings:
                for stage in ("before_recompute", "after_recompute"):
                    sketches = reading[stage]["sketches"]
                    if len(sketches) != (2 if recipe == "P04" else 1):
                        raise ValueError("Fusion sketch count differs from the authoring history")
                    for sketch in sketches:
                        check_sketch(sketch)
    cut = result["recipes"]["P04"]
    if cut["verified_support_faces"] != 14 or cut["verified_cut_participants"] != 14:
        raise ValueError("P04 requires every before-sketch face and pre-cut participant")
    return history, {**result, "windows": windows, "historical_lineage": history["historical_lineage"]}


def replay(root, entry, folder):
    history, result = verify(
        root, folder, entry["input_sha256"], entry["source_revision"], entry["lineage_revision"]
    )
    if sha256(probe.json_bytes(result)).hexdigest() != entry["report_sha256"]:
        raise ValueError("The independently recorded Windows report differs")
    recipe = entry["recipe"]
    observed = {
        row["path"].rsplit("/", 1)[1]: row["sha256"]
        for capture in history["captures"]
        if capture["application"] == "fusion" and capture["recipe_id"] == recipe
        for row in capture["native_files"]
    }
    return observed, result["recipes"][recipe]


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Prepare or verify a licensed Windows P01–P04 operator run")
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("prepare").add_argument("--output", required=True, type=Path)
    check = commands.add_parser("verify")
    check.add_argument("--directory", type=Path, required=True)
    check.add_argument("--source-revision", required=True)
    check.add_argument("--phase-b-sha256", required=True)
    args = parser.parse_args()
    try:
        if args.command == "prepare":
            data = prepare(args.output.absolute())
        else:
            if not re.fullmatch(r"[0-9a-f]{40}", args.source_revision):
                raise ValueError("Require a full source commit")
            git(ROOT, "merge-base", "--is-ancestor", args.source_revision, "HEAD")
            _, data = verify(
                ROOT,
                directory(args.directory),
                args.phase_b_sha256,
                args.source_revision,
                read_contract(CONTRACT)["source_revision"],
            )
        sys.stdout.buffer.write(probe.json_bytes(data))
    except (
        OSError,
        ValueError,
        RuntimeError,
        TypeError,
        LookupError,
        OverflowError,
        subprocess.SubprocessError,
    ) as error:
        parser.exit(1, f"Windows paired evidence refused: {error}\n")
