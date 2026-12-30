import argparse
import json
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "re" / "automation"))

from P04LicensedSupport import AREA_TOLERANCE_MM2, licensed_cases, measured_support, perimeter_area
from CutHistoryGraph import effective_axis, extent, plane_metrics
from P04FinalBodyEvidence import compare_mass, solidworks_body
from PairedCaptureIntake import GitSnapshot, require, sha256
from PairedEvidenceManifest import MAX_RECORD, directory, read_sealed, unique

PLAN = "42a0e176266f12b4600832b201b08969970095cfaf2bde5ee25069fb5eee4360"
RECEIPT = "42ce3bf770e9429a2d43a95fa5bc04edbc958fcfbb68bcd45ceda8258420a896"
RUNS = {
    "SupportRoster01": "6dfde2fefb347858e37935aea2f4316b6e79abc1464ef956dfafb73de740a830",
    "IdentityRoster01": "9494817e95c847e255fefd50014fd95fa8bfc385e74d3ba8580c9e01168901ff",
}
STAGES = {
    "finished": "as opened",
    "pre_cut": "before cut",
    "pre_sketch": "after boss",
    "restored": "after rebuild",
}
CLEAN = {"errors": 0, "warnings": 0}


def sealed(path, digest):
    return json.loads(read_sealed(path, digest, MAX_RECORD), object_pairs_hook=unique)


def session(folder, digest, plan):
    outcome = sealed(folder / "Outcome.json", digest)
    report = sealed(folder / "Report.json", outcome["report_sha256"])
    require(
        outcome["application"] == "solidworks"
        and outcome["job_status"] == outcome["application_status"] == "completed"
        and outcome["confirmed_exit"] is True
        and outcome["forced_cleanup"] is False
        and report["status"] == "complete"
        and report["background"] is True
        and report["visible"] is False
        and report["build"] == plan["build"] == outcome["build"]
        and report["pid"] == outcome["pid"]
        and report["started"] == outcome["started"]
        and report["plan_sha256"] == outcome["plan"] == PLAN
        and report["begin"] < report["finish"],
        "incomplete owned SOLIDWORKS session",
    )
    for phase in ("before", "after"):
        control = report[phase]
        require(
            control["open"] == CLEAN
            and control["sha256"] == plan["sha256"][plan["control"]]
            and control["volume_mm3"] == outcome["control_" + phase]
            and abs(control["volume_mm3"] - 881814.3482038013) <= 0.001,
            "control failed",
        )
    rows = {row["sha256"]: row for row in report["cases"]}
    require(len(rows) == len(report["cases"]) == outcome["case_count"] == 11, "incomplete native roster")
    return (
        report,
        rows,
        {
            key: outcome[key]
            for key in (
                "report_sha256",
                "script_sha256",
                "submitted_sha256",
                "control_before",
                "control_after",
            )
        },
    )


def check_faces(rows):
    require(set(rows) == set(STAGES.values()), "incomplete historical comparison")
    matched = distinct = byte_matches = 0
    for stage in rows.values():
        require(len(stage) == 6, "incomplete boss face roster")
        for index, result in enumerate(stage):
            require(
                result["resolved"] == 0
                and result["object_match"] == result["reference_match"] == int(index == 0),
                "historical object and reference identity disagree",
            )
            matched += result["object_match"]
            distinct += 1 - result["object_match"]
            byte_matches += int(result["bytes_equal"])
    return matched, distinct, byte_matches


def center(role, axis, depth):
    vertices = [point for _, segment in role.perimeter for point in segment]
    return [math.fsum(p[i] for p in vertices) / len(vertices) + d * depth / 2 for i, d in enumerate(axis)]


def compare_case(asset, graph, old, rows, tolerances):
    name = Path(asset["path"]).name
    normal, offset = plane_metrics(graph.cut.plane)
    area = perimeter_area(graph.base.perimeter, normal)
    opening = perimeter_area(graph.cut.perimeter, normal)
    base, height = extent(graph.base, graph.parameters, False)
    end, depth = extent(graph.cut, graph.parameters, True)
    require(
        base == "blind" and 0 < opening < area and (depth is None or 0 < depth < height),
        "invalid P04 profile",
    )
    boss = {
        "volume_mm3": area * height,
        "center_of_mass_mm": center(graph.base, effective_axis(graph.base, graph.parameters), height),
    }
    removed = opening * (height if depth is None else depth)
    support = graph.support.query["native_source_id"]
    finished = []
    for phase in ("before_rebuild", "after_rebuild"):
        face = measured_support(old[phase])
        body = solidworks_body(old[phase])
        require(
            face["owner_native_id"] == support
            and abs(face["offset_mm"] - offset) <= tolerances["length_mm_absolute"]
            and math.dist(face["measured_normal"], normal) <= tolerances["angle_rad_absolute"]
            and abs(face["visible_cap_area_mm2"] - (area - opening)) <= AREA_TOLERANCE_MM2,
            "historical saved cap disagrees with licensed observations",
        )
        finished.append(body)
    first, repeat = rows
    require(
        first["selection"] == repeat["selection"] and first["cut_feature"] == repeat["cut_feature"],
        "selection changed",
    )
    selection = repeat["selection"]
    require(
        selection["end_condition"] == int(end == "through_all")
        and (
            depth is None or abs(selection["raw_depth_m"] * 1000 - depth) <= tolerances["length_mm_absolute"]
        )
        and selection["feature_scope"] is selection["scope_during"] is True
        and selection["auto_select"]
        is selection["auto_during"]
        is selection["reverse"]
        is selection["both"]
        is False
        and selection["selected_count"] == 1
        and selection["selected_is_support_body"] == [True],
        "cut extent or selected body changed",
    )
    for row in rows:
        require(
            row["open"] == CLEAN
            and row["name"] == name
            and row["sha256"] == asset["sha256"]
            and row["parents"] == ["CutSketch", "BlindBoss", "Origin"]
            and row["base_creates_body"] is True
            and row["boss_feature"] == support != row["cut_feature"]
            and row["cut"] == ("BlindCut" if end == "blind" else "ThroughAllCut"),
            "unexpected cut history",
        )
        for stage in STAGES:
            intact = stage in ("pre_sketch", "pre_cut")
            reading = row[stage]
            body = reading["body"]
            require(
                reading["producer"] == "BlindBoss"
                and reading["feature_id"] == support
                and reading["matched_sketch"] is (stage != "pre_sketch")
                and math.dist(reading["normal"], normal) <= tolerances["angle_rad_absolute"]
                and abs(reading["area_mm2"] - (area if intact else area - opening)) <= AREA_TOLERANCE_MM2,
                name + " " + stage + " support changed",
            )
            mass = {"center_of_mass_mm": body["centroid_mm"], "volume_mm3": body["volume_mm3"]}
            expected = boss["volume_mm3"] if intact else boss["volume_mm3"] - removed
            require(
                abs(body["volume_mm3"] - expected)
                <= max(tolerances["volume_mm3_absolute"], expected * tolerances["volume_relative"]),
                "unexpected cut volume",
            )
            for reference in [boss] if intact else finished:
                counts = [6, 12] if intact else reference["counts"][:2]
                require(
                    [body["faces"], body["edges"]] == counts
                    and compare_mass(mass, reference, tolerances)["within_declared_tolerances"],
                    name + " " + stage + " mass or topology changed",
                )
    for stage in STAGES:
        left, right = first[stage], repeat[stage]
        require(
            abs(left["area_mm2"] - right["area_mm2"]) <= AREA_TOLERANCE_MM2
            and math.dist(left["body"]["centroid_mm"], right["body"]["centroid_mm"])
            <= tolerances["length_mm_absolute"]
            and abs(left["body"]["volume_mm3"] - right["body"]["volume_mm3"])
            <= tolerances["volume_mm3_absolute"],
            "process repeat differs",
        )
    return {
        "variant": asset["variant"],
        "sha256": asset["sha256"],
        "termination": end,
        "intact_mm2": round(repeat["pre_sketch"]["area_mm2"], 9),
        "visible_mm2": round(repeat["finished"]["area_mm2"], 9),
        "boss_mm3": round(repeat["pre_cut"]["body"]["volume_mm3"], 9),
        "restored_mm3": round(repeat["restored"]["body"]["volume_mm3"], 9),
        "selected_support_bodies": selection["selected_count"],
    }


def replay(root):
    require(
        root.is_absolute() and ".." not in root.parts and not directory(root).is_relative_to(ROOT),
        "use a private directory outside the checkout",
    )
    plan = sealed(HERE / "StageInputs.json", PLAN)
    snapshot = GitSnapshot(ROOT)
    for path, digest in plan["sha256"].items():
        require(sha256(snapshot.blob(plan["revision"], path)) == digest, "stage plan changed")
    cut = root / "Evidence" / "Cut"
    receipt = sealed(cut / "receipt.json", RECEIPT)
    for name in ("plan", "measurements"):
        read_sealed(cut / (name + ".json"), receipt[name + "_sha256"], MAX_RECORD)
    provenance, tolerances, cases = licensed_cases(cut, RECEIPT)
    (first, original, first_info), (second, repeated, second_info) = [
        session(root / name, digest, plan) for name, digest in RUNS.items()
    ]
    require(
        first["finish"] < second["begin"]
        and first["pid"] != second["pid"]
        and first["started"] != second["started"]
        and second["historical_sha256"] == provenance["licensed_measurements_sha256"]
        and original.keys() == repeated.keys(),
        "missing attested restart or historical measurement",
    )
    results, comparisons = [], []
    for asset, graph, old in cases:
        key = asset["sha256"]
        require(key == plan["sha256"][asset["path"]] and key in original, "archive roster changed")
        results.append(compare_case(asset, graph, old, (original.pop(key), repeated[key]), tolerances))
        comparisons.append(check_faces(repeated[key]["historical_faces"]))
    require(
        not original and sum(case["termination"] == "through_all" for case in results) == 1,
        "incomplete termination coverage",
    )
    matched, distinct, raw = (sum(group) for group in zip(*comparisons, strict=True))
    return {
        "schema": 1,
        "scope": "P04 SOLIDWORKS native support and cut selection only",
        **provenance,
        "collector_inputs_revision": plan["revision"],
        "plan_sha256": PLAN,
        "outcomes_sha256": RUNS,
        "sessions": [first_info, second_info],
        "matched_support": matched,
        "distinct_controls": distinct,
        "identical_reference_bytes": raw,
        "stages_per_session": len(results) * len(STAGES),
        "cases": results,
        "qualified_pairs": 0,
        "qualification": "not_evaluated",
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Reconcile the archived P04 receipt and two sealed SOLIDWORKS runs."
    )
    parser.add_argument("--operator-root", type=Path, required=True)
    try:
        result = replay(parser.parse_args().operator_root)
    except (OSError, ValueError, KeyError, TypeError) as failure:
        parser.exit(1, f"Stage replay refused ({type(failure).__name__})\n")
    print(json.dumps(result, indent=2, sort_keys=True, allow_nan=False))
