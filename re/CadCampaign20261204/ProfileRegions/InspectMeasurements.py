import argparse
import hashlib
import json
from math import isclose, pi
from pathlib import Path


KMeasurements = "bc22dd420fe642602bc717825be70ed880e202e122bffad2811eaf4d07f657a6"


def inspect(value, path, rows):
    if isinstance(value, dict):
        if "sketches" in value:
            profile = next((item for item in value["sketches"] if item["name"] == "RecipeProfile"), None)
            if profile is not None:
                circles = [item for item in profile["entities"] if item["construction"] is False and "radius_mm" in item]
                if len(circles) != 1:
                    raise ValueError(f"Expected measured single-circle profile at {path}")
                circle = circles[0]
                expected = pi * circle["radius_mm"] ** 2
                rows.append({
                    "observation": path,
                    "support_type": profile["support_type"],
                    "fully_defined": profile["fully_defined"],
                    "constraint_status": profile["constraint_status"],
                    "region_count": profile["region_count"],
                    "circle_radius_mm": circle["radius_mm"],
                    "circle_center_world_mm": circle["center_world_mm"],
                    "section_area_mm2": profile["section_area_mm2"],
                    "circle_area_from_measured_radius_mm2": expected,
                    "area_agrees_with_measured_circle": isclose(profile["section_area_mm2"], expected, rel_tol=1e-9, abs_tol=1e-6),
                    "section_center_world_mm": profile["section_center_world_mm"],
                    "region_boundary_evidence_present": "profile_topology" in profile,
                })
        for name, item in value.items():
            inspect(item, f"{path}/{name}", rows)
    elif isinstance(value, list):
        for index, item in enumerate(value):
            inspect(item, f"{path}/{index}", rows)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--measurements", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    raw = args.measurements.read_bytes()
    if hashlib.sha256(raw).hexdigest() != KMeasurements:
        raise ValueError("Measurements differ from the preserved native receipt")
    measured = json.loads(raw)
    rows = []
    inspect(measured["observations"], "observations", rows)
    if not rows or any(row["region_count"] != 2 or not row["area_agrees_with_measured_circle"] for row in rows):
        raise ValueError("Preserved profile evidence differs from the recorded finding")
    result = {
        "schema_version": 1,
        "source_revision": "c002199a9bd492c77eb3392940468f92bf7cc7a4",
        "measurements_sha256": KMeasurements,
        "application": measured["application"],
        "exact_application_build": measured["exact_application_build"],
        "recipe_id": measured["recipe_id"],
        "observations": rows,
        "observed_readings": len(rows),
        "status": "withheld; scalar evidence extraction completed, not native acceptance",
        "region_mechanism": "not found; support-face complementary region is an unproven candidate",
        "remaining": "Measure each region boundary and selected feature contour; qualify coordinate frames and every native gate before any verifier repair",
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("x") as target:
        json.dump(result, target, indent=2)
        target.write("\n")
    print(json.dumps({"observed_readings": len(rows), "status": result["status"]}))


if __name__ == "__main__":
    main()
