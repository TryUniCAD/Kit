import argparse
from collections import Counter
import json
import math
from pathlib import Path
import sys

from StageReplay import ROOT, directory, require, sealed

REPORTS = {
    "PrincipalReadbackEvidence": "49f1ce0ed13f2c0092d37bff80125ee0dc5072ffff630750648a8fda792980bf",
    "RectanglePairEvidence": "0a84c3d10e83feed192c0d69f7f69477c5fa0843836376c142a72bd274fc646e",
    "P04LicensedSketch": "18847b05335272d41b7d1286f35e0a0ec1e9bab1ebc7e0b39f2d269e96ee16f9",
    "CutHistoryEvidence": "c9a9ca61ff8db924829ee332e6b03afaeaca6de836fd1dd4620f56f96dc1a087",
    "FusionP04RelationEvidence": "8a5ea4dfb4ee3e6dcd8b38e13a5b2049693bb799c50e955e49983aa64a7649d3",
    "FusionCutCenterEvidence": "4710c3797a353177650acff289019173ad1d3a450d8eff49c54872aa6e5c6256",
}
STAGES = "before_rebuild", "after_rebuild"


def index(rows, field):
    result = {row[field]: row for row in rows}
    require(len(result) == len(rows), "non-unique source")
    return result


def world(point, matrix):
    require(len(matrix) == 16 and matrix[12] == 1, "expected unit sketch transform")
    translated = [1000 * (v - d) for v, d in zip(point["local_m"], matrix[9:12], strict=True)]
    return [math.sumprod(matrix[i : i + 3], translated) for i in (0, 3, 6)]


def dimension_order(sketch, expected, tolerance):
    orders = {}
    sizes = {row["name"]: row for row in sketch["dimensions"] if row["driven_state"] == 2}
    require(sizes.keys() == expected.keys() and len(sizes) == 2, "unexpected size dimensions")
    for name, dimension in sizes.items():
        first, second = [
            world(point, sketch["model_to_sketch_transform"]) for point in dimension["attachments"]
        ]
        start, end = expected[name]
        equal = max(math.dist(first, start), math.dist(second, end)) <= tolerance
        reverse = max(math.dist(first, end), math.dist(second, start)) <= tolerance
        require(equal != reverse, "missing or ambiguous measured side")
        require(abs(math.dist(start, end) - 1000 * dimension["system_value"]) <= tolerance, "size differs")
        orders[name] = "reversed" if reverse else "same"
    return orders


def fusion_operands(profile, tolerance):
    points = {}
    for edge in profile["ordered_profile_edges"]:
        for end in ("start", "end"):
            identity = edge["saved_line"][end + "_point_id"]
            position = edge["historical_world_line"][end + "_world_mm"]
            require(
                math.dist(points.setdefault(identity, position), position) <= tolerance, "endpoint mismatch"
            )
    require(len(points) == 4, "incomplete rectangular boundary")
    return {
        name: [points[point] for point in row["dimension"]["entity_ids"]]
        for name, row in profile["size_dimensions"].items()
    }


def compare_center(sketch, archive, tolerance):
    matrix = sketch["model_to_sketch_transform"]
    points = [world(point, matrix) for point in sketch["points"]]
    require(len(points) == 4, "expected four measured cut corners")
    midpoint = [math.fsum(axis) / 4 for axis in zip(*points, strict=True)]
    require(math.dist(midpoint, archive["center_world_mm"]) <= tolerance, "measured cut center differs")
    diagonal = archive["historical_construction_diagonal"]
    for end in ("start_world_mm", "end_world_mm"):
        require(
            sum(math.dist(point, diagonal[end]) <= tolerance for point in points) == 1,
            "diagonal corner differs",
        )
    return midpoint


def compare_both(sketches, expected, tolerance, counts):
    before, after = [dimension_order(sketch, expected, tolerance) for sketch in sketches]
    require(before == after, "operand order changed on rebuild")
    counts.update(before.items())


def compare_cuts(cases, raw, reports, counts, tolerance):
    relations = {row["source"]["variant"]: row for row in reports["FusionP04RelationEvidence"]["archives"]}
    centers = {row["source"]["variant"]: row for row in reports["FusionCutCenterEvidence"]["archives"]}
    history = reports["CutHistoryEvidence"]["pairs"]
    positions = {}
    for case in cases:
        variant = case["variant"]
        entry, center, pair = relations.pop(variant), centers.pop(variant), history[variant]
        sw = pair["sources"]["solidworks"]
        require(
            sw["sha256"] == case["sha256"]
            and entry["source"] == center["source"]
            and entry["source"]["sha256"] == pair["sources"]["fusion"]["sha256"],
            "P04 archive mismatch",
        )
        observed = raw.pop(Path(sw["path"]).name)
        require(case["native"][STAGES[0]] == case["native"][STAGES[1]], "constraint inventory changed")
        stages = [{row["feature"]["name"]: row for row in observed[step]["sketches"]} for step in STAGES]
        for name, profile in entry["rectangles"].items():
            compare_both(
                [stage[name] for stage in stages], fusion_operands(profile, tolerance), tolerance, counts
            )
        before, after = [compare_center(stage["CutSketch"], center, tolerance) for stage in stages]
        require(math.dist(before, after) <= tolerance, "cut center moved on rebuild")
        positions[variant] = [round(x, 9) for x in before]
    require(
        not raw and not relations and not centers and len(positions) == len(history) == 11, "incomplete cuts"
    )
    return positions


def replay(root):
    require(
        root.is_absolute() and ".." not in root.parts and not directory(root).is_relative_to(ROOT),
        "use a private directory outside the checkout",
    )
    reports = {name: sealed(root / "Reports" / (name + ".json"), digest) for name, digest in REPORTS.items()}
    principal = reports["PrincipalReadbackEvidence"]
    cuts = reports["P04LicensedSketch"]
    tolerance = cuts["length_tolerance_mm"]
    native = sealed(
        root / "Evidence/Principal/readback.measurements.json", principal["readback_sha256"]["measurements"]
    )
    raw = index(native["run"]["observations"], "file")
    measured = index(principal["cases"], "file")
    counts = Counter()
    bosses = []
    for case in reports["RectanglePairEvidence"]["pairs"]:
        source = case["sources"]["solidworks"]
        name = Path(source["path"]).name
        witness, observed = measured.pop(name), raw.pop(name)
        require(witness["native"]["sha256"] == source["sha256"], "principal archive mismatch")
        expected = {
            key: value["fusion"]["operands_world_mm"]
            for key, value in case["rectangle"]["dimensions"].items()
        }
        compare_both([observed[stage]["sketch"] for stage in STAGES], expected, tolerance, counts)
        if case["recipe_id"] == "P03":
            saved = case["boss"]["fusion"]["displacement_mm"]
            for stage in STAGES:
                vector = witness[stage]["boss"]["signed_extent_world_mm"]
                require(math.dist(saved, vector) <= tolerance, "signed boss extent differs")
            bosses.append(case["variant"])
    require(not raw and not measured and len(bosses) == 8, "incomplete principal sketches")
    observed = sealed(root / "Evidence/Cut/measurements.json", cuts["licensed_measurements_sha256"])
    positions = compare_cuts(
        cuts["cases"], index(observed["run"]["observations"], "file"), reports, counts, tolerance
    )
    require(counts.total() == 72, "incomplete driving dimension inventory")
    return {
        "scope": "SOLIDWORKS attachments vs saved Fusion bindings and historical measurements",
        "reports_sha256": REPORTS,
        "length_tolerance_mm": tolerance,
        "per_stage": [
            {"dimension": k, "order": order, "count": n} for (k, order), n in sorted(counts.items())
        ],
        "stages": STAGES,
        "signed_boss_variants": sorted(bosses),
        "cut_centers_world_mm": positions,
        "fresh_fusion": "unverified",
        "qualified_pairs": 0,
        "qualification": "not_evaluated",
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Compare measured sketch operands with the original Fusion archive bindings."
    )
    parser.add_argument("--operator-root", type=Path, required=True)
    try:
        result = replay(parser.parse_args().operator_root)
    except (OSError, ValueError, KeyError, TypeError) as failure:
        parser.exit(1, f"Operand replay refused ({type(failure).__name__})\n")
    sys.stdout.buffer.write((json.dumps(result, indent=2, sort_keys=True, allow_nan=False) + "\n").encode())
