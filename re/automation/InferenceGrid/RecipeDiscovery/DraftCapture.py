# SPDX-License-Identifier: MIT
"""Compile development-only frame probes from independently checked draft controls."""
from argparse import ArgumentParser
from hashlib import sha256
from json import dumps
from pathlib import Path
import re
import sys
from tempfile import TemporaryDirectory

sys.path[:0] = [str(Path(__file__).resolve().parents[2]), str(Path(__file__).resolve().parents[4] / "src")]

from CaptureTools.Catalogue.SolidWorks.VerifySolid import VerifySolid
from InferenceGrid.Authoring.BuildAuthorPlan import BuildAuthorPlan
from InferenceGrid.Authoring.ReadCases import MakeCase
from InferenceGrid.FeatureCatalogue import ReadCatalogue
from InferenceGrid.RecipeDiscovery.DiscoverRecipes import DiscoverRecipes
from InferenceGrid.RecipeDiscovery.DraftCases import CompileDrafts
from InferenceGrid.RecipeDiscovery.RecipeInputs import RecipeInputs
from Records import digest, read_record

BASIS = {"front": "XY", "right": "YZ", "top": "XZ"}
BOSS = "family:extrude:boss-base-extrude"


def lower(values, fixed):
    if set(values) != {"plane", "width_mm"} or values["plane"] not in BASIS:
        raise ValueError("unsupported primary plane")
    width = values["width_mm"]
    if type(width) not in (int, float) or not 1 <= width <= 100:
        raise ValueError("width outside the draft domain")
    return {"application": "solidworks", "feature": BOSS,
            "parameters": {"width_mm": width, "height_mm": fixed["rectangle_height_mm"],
                           "depth_mm": fixed["extrusion_depth_mm"]},
            "options": {"basis": BASIS[values["plane"]], "direction": 1, "termination": "blind"}}


def compile_program(catalogue, scope, revision):
    if not re.fullmatch("[0-9a-f]{40}", revision):
        raise ValueError("require the full scheduling revision")
    inventory = DiscoverRecipes(catalogue)
    drafts = CompileDrafts(inventory)
    entry = drafts["entries"].get(scope)
    if not entry or entry["status"] != "provisional":
        raise ValueError("held: no provisional discovery draft")
    # Match the complete typed probe contract, never prose or a guessed feature alias.
    fixed = entry["fixed"]
    if (set(fixed) != {"rectangle_height_mm", "extrusion_depth_mm", "precision",
                       "default_dimension_tolerance_mm", "length_display_unit"}
            or fixed["precision"] != 3 or fixed["default_dimension_tolerance_mm"] != 0.05
            or fixed["length_display_unit"] != "mm"
            or any(type(fixed[k]) not in (int, float) or not 1 <= fixed[k] <= 100
                   for k in ("rectangle_height_mm", "extrusion_depth_mm"))
            or entry["controls"] != {"plane": {"type": "enum", "values": ["front", "top", "right"]},
                                     "width_mm": {"type": "real", "unit": "mm", "min": 1, "max": 100}}):
        raise ValueError("held: unsupported draft operation")
    if inventory["entries"][BOSS]["status"] != "ready":
        raise ValueError("held: underlying builder unavailable")
    for negative in entry["refusals"]:
        try:
            lower(negative["values"], fixed)
        except ValueError:
            continue
        raise ValueError("held: negative control compiled")
    overrides, roster, selections = [], {}, {}
    widths = {plane: set() for plane in BASIS}
    for variation in entry["variations"]:
        values = variation["values"]
        override = lower(values, fixed)
        selection = MakeCase("solidworks", BOSS, override, "discovery", Required=True)
        case = selection["case"]
        identity = "solidworks:" + case["id"]
        if case["recipe"] != "P03" or identity in roster:
            raise ValueError("held: changed route or duplicate sample")
        widths[values["plane"]].add(values["width_mm"])
        selections[identity] = selection
        overrides.append(override)
        roster[identity] = variation["case_id"]
    if (not set.intersection(*widths.values()) or max(map(len, widths.values())) < 3
            or len(entry["refusals"]) < 3):
        raise ValueError("held: incomplete discovery controls")
    cases = {"schema_version": 1, "cases": overrides}
    with TemporaryDirectory() as work:
        path = Path(work) / "Cases.json"
        path.write_text(dumps(cases, allow_nan=False), encoding="utf-8")
        plan = BuildAuthorPlan({"solidworks": catalogue}, revision, path)
    if plan["samples"] != selections or RecipeInputs() != inventory["input_pins"]:
        raise ValueError("held: planner or source drift")
    report = dict(scope=scope, source_revision=revision, cases_sha256=digest(cases),
                  draft_sha256=drafts["source_tree_sha256"], source_sha256=inventory["source_tree_sha256"],
                  measurement_digest=entry["measurement_digest"], samples=roster,
                  planner_sha256=plan["inputs_sha256"], capture_authorized=False,
                  native_acceptance="not_established", status="development_probe")
    return cases, report, selections


def readback(root, selections):
    results = {}
    for identity, selection in selections.items():
        case = dict(selection["case"])
        case.pop("id")
        pin = sha256((dumps(case, sort_keys=True, allow_nan=False) + "\n").encode()).hexdigest()
        folder = root / ("Case" + pin[:16])
        config = folder / "ConfiguredCase.json"
        if folder.is_symlink() or config.is_symlink() or sha256(config.read_bytes()).hexdigest() != pin:
            raise ValueError("readback differs from the planned sample")
        verified = VerifySolid(case, folder)
        if verified["configuration_sha256"] != pin:
            raise ValueError("configuration changed during readback")
        results[identity] = {"configuration_sha256": verified["configuration_sha256"],
                             "measurements_sha256": verified["receipt"]["measurement_receipt_sha256"],
                             "archives": [row["sha256"] for row in verified["archives"]]}
    return results


def main():
    parser = ArgumentParser(allow_abbrev=False)
    parser.add_argument("--catalogue", type=Path, required=True)
    parser.add_argument("--scope", required=True)
    parser.add_argument("--revision", required=True)
    parser.add_argument("--manifest", type=Path, required=True)
    action = parser.add_mutually_exclusive_group(required=True)
    action.add_argument("--output", type=Path)
    action.add_argument("--readback", type=Path)
    args = parser.parse_args()
    try:
        cases, report, selections = compile_program(ReadCatalogue(args.catalogue, None), args.scope, args.revision)
        if args.output:
            if args.output.exists() or args.output.absolute() == args.manifest.absolute():
                raise ValueError("use distinct new output and manifest files")
            with args.manifest.open("x", encoding="utf-8", newline="\n") as stream:
                stream.write(dumps(report, sort_keys=True, allow_nan=False) + "\n")
            with args.output.open("x", encoding="utf-8", newline="\n") as stream:
                stream.write(dumps(cases, sort_keys=True, allow_nan=False) + "\n")
        else:
            if digest(read_record(args.manifest)) != digest(report):
                raise ValueError("readback requires the original compilation manifest")
            report["readback"] = readback(args.readback, selections)
        print(dumps(report, sort_keys=True, allow_nan=False))
    except (ValueError, KeyError, TypeError, OSError) as error:
        parser.exit(1, f"draft capture refused: {error}\n")


if __name__ == "__main__":
    main()
