import argparse
from hashlib import sha256
import json
from pathlib import Path
import sys


def encoded(value):
    return (
        json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n"
    ).encode()


def require(value, message):
    if not value:
        raise ValueError(message)


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def main():
    parser = argparse.ArgumentParser(
        description="Correlate three actual simple blind hole definitions, selected support and current derived geometry without qualifying conversion"
    )
    parser.add_argument(
        "--root", type=Path, default=Path(__file__).resolve().parents[3]
    )
    parser.add_argument("--reader-root", type=Path, required=True)
    parser.add_argument("--pins", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    root, reader, output = (
        args.root.resolve(),
        args.reader_root.resolve(),
        args.output.resolve(),
    )
    require(
        not output.exists() and not output.is_relative_to(root),
        "choose unused external evidence directory",
    )
    initial = {
        str(path.relative_to(reader)): digest(path)
        for path in (reader / "src").rglob("*")
        if path.is_file() and path.suffix != ".pyc" and "__pycache__" not in path.parts
    }
    custody_path = reader / "SourceCustody.json"
    custody_raw = custody_path.read_bytes()
    custody = json.loads(custody_raw)
    require(
        custody["revision"] == "501af185c4a3a3d8ab0086caa4307baf06a88760"
        and all(custody["files"].get(name) == value for name, value in initial.items())
        and set(custody["files"]) == set(initial),
        "frozen authored source differs from accepted custody",
    )
    truth_paths = [
        "re/CadCampaign20261204/FusionHoleSemantics/NativeTruth.json",
        "re/CadCampaign20261204/FusionSemantics/GroundTruth.json",
        "re/CadCampaign20261204/FusionCurvedSemantics/InputScope.json",
        "re/CadCampaign20261204/FusionNative/PhaseVerification.json",
        "re/CadCampaign20261204/FusionNative/InputProvenance.json",
    ]
    truths = {name: digest(root / name) for name in truth_paths}
    truth = json.loads((root / truth_paths[0]).read_bytes())
    prior = json.loads((root / truth_paths[1]).read_bytes())
    geometry_truth = json.loads((root / truth_paths[2]).read_bytes())
    phases = json.loads((root / truth_paths[3]).read_bytes())
    require(
        truth["schema"] == 1
        and len(truth["cases"]) == 3
        and truth["cases"]
        == [case for case in prior["cases"] if case["recipe"] == "hole-simple"],
        "bounded native hole truth differs from recorded API corpus",
    )
    require(
        phases["native_verification"] == "passed"
        and phases["decode_qualified"] is False
        and phases["capture_source_revision"] == truth["capture_source_revision"],
        "native phase verification is not the measured capture",
    )
    for phase in phases["phases"]:
        wanted = truth["native_reports"][phase["phase"]]
        require(
            phase["status"] == "complete"
            and not phase["errors"]
            and wanted["report_sha256"] == phase["report_sha256"]
            and wanted["receipt_sha256"] == phase["receipt_sha256"]
            and wanted["native_capture_verified"] is True,
            "native phase evidence differs",
        )
    tools = {path.name: digest(path) for path in Path(__file__).parent.glob("*.py")}
    axial_path = Path(__file__).parent.parent / "FusionCurvedSemantics/DecodeAxial.py"
    shared_tools = {
        "re/CadCampaign20261204/FusionCurvedSemantics/DecodeAxial.py": digest(
            axial_path
        )
    }
    pinned = json.loads(args.pins.read_bytes()) if args.pins else None
    if pinned:
        require(
            pinned["tools"] == tools and pinned["shared_tools"] == shared_tools,
            "research tool hashes differ from accepted pins",
        )
        require(
            all(
                initial.get(name) == value
                for name, value in pinned["reader_sources"].items()
            ),
            "reader source hashes differ from accepted pins",
        )
        require(
            pinned["truths"] == truths,
            "native ground truth hashes differ from accepted pins",
        )
    sys.path[:0] = [str(reader / "src"), str(axial_path.parent)]
    from convert.Formats.Fusion.DocumentCodec.ReadDocument import ReadDocument
    from convert.adapters.Fusion.Native.Graph.BuildGraph import BuildGraph
    from DecodeHole import decode_hole
    from CheckContradictions import check_contradictions

    results, input_pins = [], {}
    for case in truth["cases"]:
        path = root / case["path"]
        require(
            not path.is_symlink()
            and path.resolve().is_relative_to(
                root / "re/CadCampaign20261204/FusionNative/Inputs"
            ),
            "unexpected hole input path",
        )
        require(
            path.stat().st_size < 64 * 1024 * 1024 and digest(path) == case["sha256"],
            "native input hash differs",
        )
        raw = path.read_bytes()
        require(
            len(raw) < 64 * 1024 * 1024 and sha256(raw).hexdigest() == case["sha256"],
            "native input hash differs",
        )
        input_pins[case["path"]] = case["sha256"]
        geometric = [
            item
            for item in geometry_truth["inputs"]
            if item["path"] == case["path"] and item["sha256"] == case["sha256"]
        ]
        require(
            len(geometric) == 1,
            "hole archive lacks independent native geometry provenance",
        )
        model = ReadDocument(raw)
        graph = BuildGraph(model)
        actual = decode_hole(model, graph, case["definition"], geometric[0])
        again = ReadDocument(raw)
        require(
            encoded(actual)
            == encoded(
                decode_hole(again, BuildGraph(again), case["definition"], geometric[0])
            ),
            "hole repeat decode differs",
        )
        contradictions = check_contradictions(
            model, graph, case["definition"], geometric[0]
        )
        results.append(
            {
                "path": case["path"],
                "sha256": case["sha256"],
                "native_observation": case["native_observation"],
                "native_reports": truth["native_reports"],
                "decoded": actual,
                "repeat_identical": True,
                "contradictory_parsed_archive_refusals": contradictions,
            }
        )
    used = {
        str(Path(module.__file__).resolve().relative_to(reader))
        for module in list(sys.modules.values())
        if getattr(module, "__file__", None)
        and Path(module.__file__).resolve().is_relative_to(reader / "src")
    }
    used.update(
        name
        for name in initial
        if name.startswith("src/convert/Formats/Fusion/")
        and name.endswith((".json", ".xz"))
    )
    reader_pins = {name: initial[name] for name in sorted(used)}
    require(
        initial
        == {
            str(path.relative_to(reader)): digest(path)
            for path in (reader / "src").rglob("*")
            if path.is_file()
            and path.suffix != ".pyc"
            and "__pycache__" not in path.parts
        },
        "frozen source changed during decode",
    )
    require(
        all(digest(root / name) == value for name, value in truths.items()),
        "native truth changed during decode",
    )
    require(
        all(digest(root / name) == value for name, value in input_pins.items()),
        "native input changed during decode",
    )
    require(
        tools
        == {path.name: digest(path) for path in Path(__file__).parent.glob("*.py")}
        and all(digest(root / name) == value for name, value in shared_tools.items()),
        "research tool changed during decode",
    )
    require(
        custody_path.read_bytes() == custody_raw,
        "authored source custody changed during decode",
    )
    pins = {
        "schema": 1,
        "reader_revision": custody["revision"],
        "reader_archive_sha256": custody["git_archive_sha256"],
        "reader_initial_closure_file_count": len(initial),
        "reader_source_custody_sha256": digest(custody_path),
        "reader_sources": reader_pins,
        "tools": tools,
        "shared_tools": shared_tools,
        "truths": truths,
        "inputs": input_pins,
    }
    require(not pinned or pinned == pins, "accepted source closure or data pins differ")
    report = {
        "schema": 1,
        "status": "bounded_hole_support_and_live_parameter_semantics_correlated; feature_and_conversion_acceptance_unqualified",
        "source_pins_sha256": sha256(encoded(pins)).hexdigest(),
        "cases": results,
        "totals": {
            "files": len(results),
            "repeat_identical": len(results),
            "native_comparison_groups": sum(
                len(row["decoded"]["checks"]) for row in results
            ),
            "exact_live_parameter_value_checks": 8 * len(results),
            "current_tool_predecessor_links": 5 * len(results),
            "parsed_archive_refusals": sum(
                len(row["contradictory_parsed_archive_refusals"]) for row in results
            ),
            "retained_opaque_span_count": sum(
                len(row["decoded"]["opaque_spans"]) for row in results
            ),
            "native_calls": 0,
            "fully_decoded_features": 0,
        },
        "mass_cache_used": False,
        "authoring_ledger_used": False,
        "direction_qualification": "stored axis is the selected plane outward axis; actual owned inward cavity interval independently binds native physical direction for measured controls only; no universal isFlipDir/bInside mapping claimed",
    }
    output.mkdir()
    (output / "SourcePins.json").write_bytes(encoded(pins))
    (output / "Report.json").write_bytes(encoded(report))
    receipt = {
        "report_sha256": digest(output / "Report.json"),
        "source_pins_sha256": report["source_pins_sha256"],
        "strict_qualified": False,
        "completed_features": 0,
    }
    (output / "Receipt.json").write_bytes(encoded(receipt))
    print(json.dumps({**receipt, **report["totals"]}))


if __name__ == "__main__":
    main()
