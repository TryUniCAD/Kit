import argparse
from collections import Counter
from hashlib import sha256
import json
from math import isclose, fsum
from pathlib import Path
import struct
import sys
import zipfile


def encoded(value):
    return (
        json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n"
    ).encode()


def digest(value):
    return sha256(value).hexdigest()


def require(condition, message):
    if not condition:
        raise ValueError(message)


def equal(a, b):
    if isinstance(a, (list, tuple)) and isinstance(b, (list, tuple)):
        return len(a) == len(b) and all(equal(x, y) for x, y in zip(a, b, strict=True))
    if isinstance(a, (float, int)) and isinstance(b, (float, int)):
        return isclose(a, b, rel_tol=1e-9, abs_tol=1e-6)
    return a == b


def coords(value):
    return [getattr(value, axis) for axis in ("x", "y", "z")]


def native_frame(sketch):
    data = sketch["model_to_sketch_transform"]
    require(len(data) == 16 and data[12] == 1, "unsupported native API frame")
    return {
        "origin": [
            -1000 * fsum(data[9 + j] * data[3 * i + j] for j in range(3))
            for i in range(3)
        ],
        "x_axis": [data[3 * i] for i in range(3)],
        "y_axis": [data[3 * i + 1] for i in range(3)],
        "z_axis": [data[3 * i + 2] for i in range(3)],
    }


def trim(measured):
    return {
        key: measured[key]
        for key in (
            "body_count",
            "surface_body_count",
            "bounds_mm",
            "center_of_mass_mm",
            "volume_mm3",
            "units_code",
            "configuration",
            "sketches",
        )
        if key in measured
    } | {
        "feature_tree": [
            {
                key: f[key]
                for key in ("name", "type", "suppressed", "parents", "operation")
                if key in f
            }
            | {
                "dimensions": [
                    {
                        key: d[key]
                        for key in ("name", "system_value", "driven_state")
                        if key in d
                    }
                    for d in f["dimensions"]
                ]
            }
            for f in measured["feature_tree"]
        ]
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--reader-root", type=Path, required=True)
    parser.add_argument("--evidence-root", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--pins", type=Path)
    parser.add_argument("--root", type=Path)
    args = parser.parse_args()
    here = Path(__file__).resolve().parent
    root = args.root.resolve() if args.root else here.parents[2]
    reader = args.reader_root.resolve()
    output = args.output.resolve()
    require(
        not output.exists() and not output.is_relative_to(root),
        "choose unused external output",
    )
    sources = {
        str(p.relative_to(reader)): digest(p.read_bytes())
        for p in (reader / "src").rglob("*")
        if p.is_file() and "__pycache__" not in p.parts
    }
    truth_raw = (here / "NativeTruth.json").read_bytes()
    scope_raw = (here / "InputScope.json").read_bytes()
    truth = json.loads(truth_raw)
    scope = json.loads(scope_raw)
    tool = digest(Path(__file__).read_bytes())
    tool_pins = {
        str(path.relative_to(here)): digest(path.read_bytes())
        for path in here.glob("*.py")
    }
    shared = here.parent / "SolidWorksCutSemantics/Verify.py"
    tool_pins["../SolidWorksCutSemantics/Verify.py"] = digest(shared.read_bytes())
    import importlib.util

    spec = importlib.util.spec_from_file_location("SharedCutVerifier", shared)
    shared_module = importlib.util.module_from_spec(spec)
    sys.modules["SharedCutVerifier"] = shared_module
    spec.loader.exec_module(shared_module)
    require(
        digest(truth_raw) == scope["native_truth_sha256"],
        "native truth differs from input scope",
    )
    require(
        len(truth["cases"]) == 2
        and sum(len(c["archives"]) for c in truth["cases"]) == 12,
        "expected two standalone rectangle cases and 12 archives",
    )
    accepted = json.loads(args.pins.read_bytes()) if args.pins else None
    if accepted:
        require(
            accepted["tool_sha256"] == tool
            and accepted["research_tool_pins"] == tool_pins
            and accepted["truth_sha256"] == digest(truth_raw)
            and accepted["input_scope_sha256"] == digest(scope_raw),
            "research tool or native truth pins differ",
        )
        require(
            all(
                sources.get(name) == value
                for name, value in accepted["reader_sources"].items()
            ),
            "reader source pins differ",
        )
    sys.path.insert(0, str(reader / "src"))
    sys.path.insert(0, str(here))
    from InspectRectangle import inspect

    modules = ()
    cases = {c["configuration_sha256"]: c for c in truth["cases"]}
    results = []
    data_pins = {}
    for batch in scope["batches"]:
        report_path = args.evidence_root / batch["report"]
        raw = report_path.read_bytes()
        require(digest(raw) == batch["report_sha256"], "raw native report differs")
        data_pins[str(report_path)] = digest(raw)
        verification = (root / batch["verification"]).read_bytes()
        require(
            digest(verification) == batch["verification_sha256"],
            "native verification receipt differs",
        )
        captured = {
            c["configuration_sha256"]: c
            for c in json.loads(raw)["cases"]
            if "native_rejection" not in c
        }
        for bundle in batch["bundles"]:
            case = cases[bundle["configuration_sha256"]]
            before, after = (
                case["controls"][k]
                for k in ("healthy_control_before", "healthy_control_after")
            )
            require(
                before["native_sha256"] == after["native_sha256"]
                and equal(before["volume_mm3"], after["volume_mm3"])
                and before["body_count"] > 0
                and before["body_count"] == after["body_count"]
                and equal(before["center_of_mass_mm"], after["center_of_mass_mm"]),
                "healthy controls differ",
            )
            require(
                {
                    name: trim(value)
                    for name, value in captured[case["configuration_sha256"]][
                        "measurements"
                    ]["observations"]["reopened_files"].items()
                }
                == case["native"],
                "native truth differs from captured API observations",
            )
            path = (
                args.evidence_root
                / ("Batch" + str(batch["batch"]) + "Bundles")
                / bundle["sha256"]
            )
            raw = path.read_bytes()
            require(
                digest(raw) == bundle["sha256"] and len(raw) == bundle["size_bytes"],
                "native bundle differs",
            )
            data_pins[str(path)] = digest(raw)
            with zipfile.ZipFile(path) as archive:
                require(
                    set(archive.namelist()) == {x["file"] for x in case["archives"]}
                    and len(archive.namelist()) == len(case["archives"]),
                    "native member roster differs",
                )
                for member in case["archives"]:
                    require(
                        Path(member["file"]).name == member["file"], "unsafe member"
                    )
                    content = archive.read(member["file"])
                    require(
                        digest(content) == member["sha256"]
                        and len(content) == member["size_bytes"],
                        "native member differs",
                    )
                    results.append(
                        {
                            "configuration_sha256": case["configuration_sha256"],
                            "file": member["file"],
                            "bundle_sha256": bundle["sha256"],
                            **inspect(content, case["native"][member["file"]], modules),
                        }
                    )
            print(
                "verified " + str(len(results)) + " standalone rectangle archives",
                flush=True,
            )
    used = {
        str(Path(m.__file__).resolve().relative_to(reader))
        for m in list(sys.modules.values())
        if getattr(m, "__file__", None)
        and Path(m.__file__).resolve().is_relative_to(reader / "src")
    }
    used.update(p for p in sources if not p.endswith(".py"))
    pins = {name: sources[name] for name in sorted(used)}
    require(
        all(
            digest((reader / name).read_bytes()) == value
            for name, value in pins.items()
        ),
        "reader source changed during decode",
    )
    require(
        all(
            digest(Path(name).read_bytes()) == value
            for name, value in data_pins.items()
        ),
        "native input changed during decode",
    )
    require(
        (here / "NativeTruth.json").read_bytes() == truth_raw
        and (here / "InputScope.json").read_bytes() == scope_raw
        and digest(Path(__file__).read_bytes()) == tool,
        "research inputs changed during decode",
    )
    counts = Counter(
        "agreement" if c["agreement"] else "mismatch"
        for r in results
        for c in r["checks"]
    )
    mismatches = Counter(
        c["field"] for r in results for c in r["checks"] if not c["agreement"]
    )
    require(len(results) == 12, "standalone rectangle corpus did not run exhaustively")
    require(
        all(
            digest((here / name).read_bytes()) == value
            for name, value in tool_pins.items()
        ),
        "research dependency source changed during decode",
    )
    source_pins = {
        "reader_sources": pins,
        "data_pins": data_pins,
        "truth_sha256": digest(truth_raw),
        "input_scope_sha256": digest(scope_raw),
        "tool_sha256": tool,
        "research_tool_pins": tool_pins,
        "source_custody_sha256": digest((reader / "SourceCustody.json").read_bytes()),
    }
    if accepted:
        require(
            source_pins == accepted,
            "accepted complete source or native input closure differs",
        )
    payload = {
        "schema": 1,
        "status": "standalone rectangle semantic comparison; native generated-output acceptance remains unqualified",
        "reader_source_revision": json.loads(
            (reader / "SourceCustody.json").read_bytes()
        )["revision"],
        "source_custody_sha256": digest((reader / "SourceCustody.json").read_bytes()),
        "source_patch_files": json.loads(
            (reader / "SourceCustody.json").read_bytes()
        ).get("patch_files", {}),
        "source_pins": pins,
        "data_pins": data_pins,
        "truth_sha256": digest(truth_raw),
        "input_scope_sha256": digest(scope_raw),
        "tool_sha256": tool,
        "research_tool_pins": tool_pins,
        "results": results,
        "totals": {
            "files": len(results),
            "cases": len(cases),
            "checks": dict(counts),
            "mismatch_fields": dict(mismatches),
            "zero_body_standalone_archives": sum(r["body_count"] == 0 for r in results),
            "fully_decoded_features": 0,
            "native_calls": 0,
        },
    }
    output.mkdir()
    raw = encoded(payload)
    (output / "Report.json").write_bytes(raw)
    (output / "SourcePins.json").write_bytes(encoded(source_pins))
    (output / "Receipt.json").write_bytes(
        encoded(
            {
                "report_sha256": digest(raw),
                "tool_sha256": tool,
                "research_tool_pins": tool_pins,
                "truth_sha256": digest(truth_raw),
                "native_acceptance": False,
            }
        )
    )
    print(json.dumps({"report_sha256": digest(raw), **payload["totals"]}))


if __name__ == "__main__":
    main()
