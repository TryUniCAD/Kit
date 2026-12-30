import argparse
from hashlib import sha256
import json
from math import isclose
from pathlib import Path
import subprocess
import sys


def ReadCase(path, read_document):
    evidence = (path / "measurements.json").read_bytes()
    native = json.loads(evidence)
    if native["authoring_process_id"] == native["reopen_process_id"]:
        raise ValueError("native readback must come from an independent process")
    observations = native["observations"]
    before, after = (
        observations[key] for key in ("healthy_control_before", "healthy_control_after")
    )
    if (
        before["body_count"] <= 0
        or before["body_count"] != after["body_count"]
        or not isclose(before["volume_mm3"], after["volume_mm3"], rel_tol=1e-10)
    ):
        raise ValueError("native controls disagree")
    saved = {Path(row["file"]).name: row for row in native["saves"]}
    reopened = observations["reopened_files"]
    if set(saved) != set(reopened) or len(saved) != len(native["saves"]):
        raise ValueError("saved and reopened archive rosters differ")
    files = []
    for name in sorted(saved):
        source = (path / name).read_bytes()
        pin = sha256(source).hexdigest()
        if pin != saved[name]["sha256"] or len(source) != saved[name]["size_bytes"]:
            raise ValueError(f"source digest differs for {name}")
        (profile,) = tuple(
            feature for feature in reopened[name]["feature_tree"]
            if feature["name"] == "RecipeProfile"
        )
        expected = {
            entry["name"]: entry["system_value"] for entry in profile["dimensions"]
        }
        for brep in (False, True):
            doc = read_document(
                source, source_format="solidworks.sldprt", strict=True,
                include_brep=brep, include_tessellation=False,
            )
            (sketch,) = tuple(sketch for sketch in doc.sketches if sketch.name == profile["name"])
            params = {p.name: p for p in doc.parameters if p.id in sketch.parameter_ids}
            if params.keys() != expected.keys():
                raise ValueError(f"reader parameter roster differs for {name}")
            comparisons = {}
            for label, metres in expected.items():
                value = params[label]
                matched = (
                    value.attributes.get("native_value") == metres
                    and isclose(value.value.value, metres * 1000, rel_tol=1e-13)
                )
                comparisons[label] = {
                    "native_metres": metres,
                    "reader_mm": value.value.value,
                    "matched": matched,
                }
            files.append(dict(file=name, sha256=pin, brep=brep, comparisons=comparisons))
    return {
        "measurement_sha256": sha256(evidence).hexdigest(),
        "application_build": native["exact_application_build"],
        "healthy_controls": True,
        "files": files,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--reader-root", type=Path, required=True)
    parser.add_argument("--case", type=Path, action="append", required=True)
    parser.add_argument("--observe", action="store_true")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    repo = args.reader_root.resolve(strict=True)
    sys.path.insert(0, str(repo / "src"))
    from convert import open_document

    cases = {path.name: ReadCase(path, open_document) for path in args.case}
    if len(cases) != len(args.case):
        raise ValueError("duplicate case names")
    result = {
        "reader_base": subprocess.check_output(
            ["git", "-C", repo, "rev-parse", "HEAD"], text=True
        ).strip(),
        "reader_sources_sha256": {
            file.name: sha256(file.read_bytes()).hexdigest()
            for file in (
                repo / "src/convert/adapters/solidworks/Core/Native.py",
                repo / "src/convert/adapters/solidworks/Core/Dimensions/ReadSketchLen.py",
            ) if file.exists()
        },
        "cases": cases,
        "native_conversion_acceptance": "not_established",
    }
    comparisons = [
        value for case in cases.values() for row in case["files"]
        for value in row["comparisons"].values()
    ]
    passed = sum(item["matched"] for item in comparisons)
    result["comparisons"] = dict(passed=passed, total=len(comparisons))
    with args.output.open("x", encoding="utf-8", newline="\n") as stream:
        json.dump(result, stream, indent=2, allow_nan=False)
        stream.write("\n")
    print(f"{passed}/{len(comparisons)} native sketch length comparisons passed")
    return 0 if args.observe or passed == len(comparisons) else 1


if __name__ == "__main__":
    raise SystemExit(main())
