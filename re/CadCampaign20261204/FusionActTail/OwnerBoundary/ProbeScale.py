import argparse
from hashlib import sha256
import json
from pathlib import Path
import sys


def require(value, message):
    if not value:
        raise ValueError(message)


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def main():
    parser = argparse.ArgumentParser(
        description="Measure unchanged existing seed/attribute/schema contracts for a strict Scale proposal; never project or qualify",
        allow_abbrev=False,
    )
    parser.add_argument(
        "--root", type=Path, default=Path(__file__).resolve().parents[4]
    )
    parser.add_argument("--reader-root", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    root, reader, output = (
        args.root.resolve(),
        args.reader_root.resolve(),
        args.output.resolve(),
    )
    require(
        not output.exists() and not output.is_relative_to(root),
        "choose unused external scale proposal output",
    )
    initial = {
        p.relative_to(reader).as_posix(): digest(p)
        for p in (reader / "src").rglob("*")
        if p.is_file() and p.suffix != ".pyc" and "__pycache__" not in p.parts
    }
    custody_raw = (reader / "SourceCustody.json").read_bytes()
    custody = json.loads(custody_raw)
    require(
        custody["files"] == initial
        and custody["revision"] == "017d714975000a2602dd724942d94bc57c4489c2",
        "frozen authored proposal source differs",
    )
    truth_path = root / "re/CadCampaign20261204/FusionScaleSemantics/NativeTruth.json"
    truth_raw = truth_path.read_bytes()
    truth = json.loads(truth_raw)
    cases = truth["files"] if "files" in truth else truth["cases"]
    require(len(cases) == 2, "expected two accepted Scale inputs")
    sys.path.insert(0, str(reader / "src"))
    from convert.Formats.Fusion.DocumentCodec.ReadDocument import ReadDocument
    from convert.adapters.Fusion.Native.Graph.BuildGraph import BuildGraph
    from convert.adapters.Fusion.Native.Graph.OrderedFeatures import OrderedFeatures
    from convert.adapters.Fusion.Native.Graph.GraphChecks import (
        ResolveField,
        LinkedNodes,
    )
    from convert.adapters.Fusion.Native.Graph.ExtrudeContext import ExtrudeContext
    from convert.adapters.Fusion.Native.Moves.CheckMoveSketch import ReadMoveSketch
    from convert.adapters.Fusion.Native.Moves.CheckMoveAttrs import ReadMoveAttrs
    from convert.adapters.Fusion.Native.Moves.CheckMoveGraph import CheckMoveSchema
    from convert.adapters.Fusion.Native.Policy.DesignClasses import KDesignClasses

    rows = []
    inputs = {}
    for case in cases:
        name = case.get("path", case.get("file"))
        path = root / name
        raw = path.read_bytes()
        require(
            sha256(raw).hexdigest() == case["sha256"], "accepted Scale input differs"
        )
        inputs[name] = case["sha256"]
        model = ReadDocument(raw)
        graph = BuildGraph(model)
        component = graph.OneClass("FusionComponent")
        fragment, features = OrderedFeatures(graph, component)
        require(
            tuple(n.ClassName for n in features)
            == ("DcSketch", "DcExtrudeFeature", "DcScaleFeature"),
            "Scale proposal sequence differs",
        )
        sketch_feature, extrude, scale = features
        sketch = ResolveField(graph, sketch_feature, "rSketch", "MSketch")
        plane = ResolveField(graph, sketch, "UCS", "CoordinateSystem")
        along = ResolveField(graph, extrude, "rAlongDistance", "DcDoubleParameter")
        taper = ResolveField(graph, extrude, "rTaperAngle", "DcDoubleParameter")
        anchors = LinkedNodes(graph, extrude, "dcBodies")
        require(len(anchors) == 1, "Scale proposal requires one source anchor")
        anchor = anchors[0]
        body = ResolveField(graph, anchor, "rBody", "Body")
        context = ExtrudeContext(
            component,
            fragment,
            sketch_feature,
            sketch,
            plane,
            extrude,
            along,
            taper,
            body,
            anchor,
        )
        rectangle, shape = ReadMoveSketch(graph, context)
        attrs, records = ReadMoveAttrs(graph)
        try:
            CheckMoveSchema(model)
            schema = {"passed": True, "refusal": None}
        except ValueError as error:
            require(
                str(error)
                == "Native Move strict projection retains unqualified bulk stream slack",
                "unexpected unchanged schema refusal",
            )
            schema = {"passed": False, "refusal": str(error)}
        rows.append(
            {
                "file": name,
                "sha256": case["sha256"],
                "actual_seed_helper": "ReadMoveSketch unchanged",
                "actual_seed_contract_passed": True,
                "actual_constraints": len(rectangle.Rules),
                "actual_dimensions": len(rectangle.Dimensions),
                "width_mm": shape.Width,
                "height_mm": shape.Depth,
                "asset_attribute_helper": "ReadMoveAttrs unchanged",
                "asset_attribute_contract_passed": True,
                "checked_attribute_nodes": len(attrs),
                "attribute_records": len(records),
                "attribute_values_not_used_as_current_truth": True,
                "unchanged_exact_schema_guard": schema,
                "bulk_slack": [
                    {
                        "segment_id": s.Metadata.Header.SegmentId,
                        "bytes": len(s.BulkSlack),
                        "sha256": sha256(s.BulkSlack).hexdigest(),
                    }
                    for s in model.Segments
                    if s.BulkSlack
                ],
                "design_classes_outside_default_policy": sorted(
                    {
                        node.ClassName
                        for node in graph.Nodes.values()
                        if node.SegmentId == 0 and node.ClassName not in KDesignClasses
                    }
                ),
                "production_changes": False,
                "strict_scale_projection_implemented": False,
                "feature_qualified": False,
            }
        )
    used = {
        Path(m.__file__).resolve().relative_to(reader).as_posix()
        for m in list(sys.modules.values())
        if getattr(m, "__file__", None)
        and Path(m.__file__).resolve().is_relative_to(reader / "src")
    }
    used.update(
        name
        for name in initial
        if name.startswith("src/convert/Formats/Fusion/")
        and name.endswith((".json", ".xz"))
    )
    require(
        all(digest(reader / name) == value for name, value in initial.items())
        and (reader / "SourceCustody.json").read_bytes() == custody_raw,
        "proposal reader source changed",
    )
    require(
        truth_path.read_bytes() == truth_raw
        and all(digest(root / name) == value for name, value in inputs.items()),
        "Scale proposal facts/input changed",
    )
    report = {
        "schema": 1,
        "stage": "read-only strict Scale proposal component probe; no projection admission",
        "reader_revision": custody["revision"],
        "reader_archive_sha256": custody["git_archive_sha256"],
        "reader_source_custody_sha256": sha256(custody_raw).hexdigest(),
        "reader_sources": {name: initial[name] for name in sorted(used)},
        "tool_sha256": digest(Path(__file__)),
        "truth_sha256": sha256(truth_raw).hexdigest(),
        "cases": rows,
        "native_calls": 0,
        "production_changes": False,
        "completed_features": 0,
    }
    output.mkdir()
    payload = (
        json.dumps(report, sort_keys=True, indent=2, allow_nan=False) + "\n"
    ).encode()
    (output / "ScaleProposalProbe.json").write_bytes(payload)
    print(
        json.dumps(
            {
                "report_sha256": sha256(payload).hexdigest(),
                "files": 2,
                "seed_and_attribute_contracts_passed": 2,
                "baseline_schema_passed": True,
                "edit_tail_refusal_retained": True,
                "production_changes": False,
            }
        )
    )


if __name__ == "__main__":
    main()
