import argparse
import hashlib
import gzip
import io
import importlib.util
import json
from pathlib import Path
import sys


def require(value, message):
    if not value:
        raise ValueError(message)


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def encode(value):
    return (
        json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n"
    ).encode()


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--root", type=Path, required=True)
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
        "choose unused external strict Scale output",
    )
    custody_raw = (reader / "SourceCustody.json").read_bytes()
    custody = json.loads(custody_raw)
    initial = custody["files"]
    require(
        all(digest(reader / name) == value for name, value in initial.items()),
        "frozen authored source differs before strict Scale verification",
    )
    stage = root / "re/CadCampaign20261204/FusionScaleSemantics/StrictGate"
    truth_path = stage.parent / "NativeTruth.json"
    truth_raw = truth_path.read_bytes()
    truth = json.loads(truth_raw)
    data = {case["path"]: digest(root / case["path"]) for case in truth["cases"]}
    require(
        all(data[case["path"]] == case["sha256"] for case in truth["cases"]),
        "native Scale input differs",
    )
    tools = {
        path.relative_to(root).as_posix(): digest(path) for path in stage.glob("*.py")
    }
    legacy_path = stage.parent / "Decode.py"
    legacy_hash = digest(legacy_path)
    sys.path[:0] = [str(reader / "src"), str(reader)]
    from convert.Formats.Fusion.DocumentCodec.ReadDocument import ReadDocument
    from convert.adapters.Fusion.State.DecodeState import DecodeState
    from interchange.document.Models.DocumentModel import CadDocument
    from interchange.Features.FeatureBoundScale import BoundScale
    from interchange.Features.BoundScaleValues import GetScaleValues
    from tests.Convert.FusionRead import OpenResearch

    baseline = truth["cases"][0]
    path = root / baseline["path"]
    document = OpenResearch(path)
    require(
        document == OpenResearch(path),
        "strict public Scale decode is not deterministic",
    )
    require(
        CadDocument.from_json(document.to_json()) == document,
        "neutral roundtrip differs",
    )
    require(
        DecodeState(document.metadata["fusion.native_state"]["model"])
        == ReadDocument(path.read_bytes()),
        "native state roundtrip differs",
    )
    require(
        document.brep is not None
        and not document.brep.validate(frozenset(v.id for v in document.bodies)),
        "strict geometry is invalid",
    )
    feature = document.feature_timeline[-1]
    require(
        isinstance(feature.definition, BoundScale), "strict Scale definition absent"
    )
    parameters = {v.id: v for v in document.parameters}
    selections = {v.id: v for v in document.selections}
    factors, center = GetScaleValues(
        feature, feature.definition, parameters, selections
    )
    native = baseline["native_readback"]
    checks = []

    def check(field, actual, expected):
        require(actual == expected, "strict native comparison differs: " + field)
        checks.append(
            {"field": field, "actual": actual, "expected": expected, "passed": True}
        )

    check("scale.name", feature.name, native["feature_tree"][-1]["name"])
    check("scale.order", feature.order, native["feature_tree"][-1]["index"])
    check(
        "scale.uniform",
        len(feature.definition.FactorParameterIds) == 1,
        native["recipe_definition"]["uniform"],
    )
    check(
        "scale.factors",
        [factors.x, factors.y, factors.z],
        [native["recipe_definition"]["parameters"]["scale_factor"]["value_internal"]]
        * 3,
    )
    check(
        "scale.center_mm",
        [center.x, center.y, center.z],
        native["recipe_definition"]["point_mm"],
    )
    by_name = {v.name: v for v in document.parameters}
    check(
        "parameter.names",
        sorted(by_name),
        sorted(v["name"] for v in native["parameters"]),
    )
    for observed in native["parameters"]:
        param = by_name[observed["name"]]
        prefix = "parameter." + param.name + "."
        check(
            prefix + "value_internal",
            param.value.value / 10 if param.value.unit == "mm" else param.value.value,
            observed["value_internal"],
        )
        check(prefix + "expression", param.expression.source, observed["expression"])
        check(
            prefix + "display_unit",
            "deg" if param.value.unit == "rad" else param.value.unit,
            observed["unit"],
        )
        role = param.attributes["native_name"]
        check(
            prefix + "role",
            None if role == "User Parameter" else role,
            observed["role"],
        )
        check(
            prefix + "dependencies",
            [parameters[v].name for v in param.expression.parameter_ids],
            observed["dependencies"],
        )
    factor = parameters[feature.definition.FactorParameterIds[0]]
    check("scale.factor.owner", factor.owner_id, feature.id)
    check(
        "scale.factor.expression",
        factor.expression.source,
        native["recipe_definition"]["parameters"]["scale_factor"]["expression"],
    )
    check(
        "scale.factor.dependencies",
        [parameters[v].name for v in factor.expression.parameter_ids],
        native["recipe_definition"]["parameters"]["scale_factor"]["dependencies"],
    )
    check(
        "scale.center.kind",
        selections[feature.definition.CenterSelectionId].query["kind"],
        "component_origin_point",
    )
    source_id = selections[feature.definition.BodySelectionIds[0]].query[
        "source_feature_id"
    ]
    check(
        "scale.source_feature.name",
        next(v.name for v in document.feature_timeline if v.id == source_id),
        native["feature_tree"][-2]["name"],
    )
    check(
        "scale.source_body_count",
        len(feature.definition.BodySelectionIds),
        len(native["recipe_definition"]["input_entities"]),
    )
    check("body.count", len(document.bodies), native["body_count"])
    body = document.bodies[0]
    observed = native["bodies"][0]
    check("body.name", body.name, observed["name"])
    check("body.solid", body.topology.solid_count == 1, observed["solid"])
    check("body.volume_mm3", body.topology.volume, observed["volume_mm3"])
    check("body.area_mm2", body.topology.surface_area, native["surface_area_mm2"])
    for field, role in [
        ("face_count", "faces"),
        ("edge_count", "edges"),
        ("vertex_count", "vertices"),
    ]:
        check("body." + field, getattr(body.topology, field), observed[role])
    bounds = body.topology.bounding_box
    check(
        "body.bounds_mm",
        [
            [bounds.minimum.x, bounds.minimum.y, bounds.minimum.z],
            [bounds.maximum.x, bounds.maximum.y, bounds.maximum.z],
        ],
        observed["bounding_box_mm"],
    )
    check(
        "body.analytic_prism_centroid_mm",
        [
            (getattr(bounds.minimum, axis) + getattr(bounds.maximum, axis)) / 2
            for axis in "xyz"
        ],
        native["center_of_mass_mm"],
    )
    check("body.final_feature_id", body.final_feature_id, feature.id)
    edit_path = root / truth["cases"][1]["path"]
    edit_model = ReadDocument(edit_path.read_bytes())
    tails = [
        {
            "segment_id": s.Metadata.Header.SegmentId,
            "bytes": len(s.BulkSlack),
            "sha256": hashlib.sha256(s.BulkSlack).hexdigest(),
        }
        for s in edit_model.Segments
        if s.BulkSlack
    ]
    try:
        OpenResearch(edit_path)
    except ValueError as error:
        refusal = str(error)
        require(
            refusal
            == "Native Scale strict projection retains unqualified bulk stream slack",
            "edit refused for an unexpected reason",
        )
    else:
        raise ValueError("edited ACT tail was admitted")
    spec = importlib.util.spec_from_file_location(
        "accepted_scale_partial_decoder", legacy_path
    )
    legacy = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(legacy)
    legacy_rows = [legacy.decode(case) for case in truth["cases"]]
    require(
        sum(len(row["native_comparisons"]) for row in legacy_rows) == 114,
        "prior complete partial field comparisons differ",
    )
    loaded = {
        Path(module.__file__).resolve().relative_to(reader).as_posix()
        for module in list(sys.modules.values())
        if getattr(module, "__file__", None)
        and Path(module.__file__).resolve().is_relative_to(reader / "src")
    }
    loaded.update(
        name for name in initial if name.startswith("src/") and not name.endswith(".py")
    )
    source_pins = {name: initial[name] for name in sorted(loaded)}
    require(
        all(digest(reader / name) == value for name, value in initial.items())
        and (reader / "SourceCustody.json").read_bytes() == custody_raw,
        "frozen complete source closure changed",
    )
    require(
        all(
            digest(root / name) == value
            for name, value in {
                **custody["production_overlays"],
                **custody["test_overlays"],
            }.items()
        ),
        "live approved candidate differs from the frozen source",
    )
    require(
        truth_path.read_bytes() == truth_raw
        and all(digest(root / name) == value for name, value in data.items())
        and digest(legacy_path) == legacy_hash
        and all(digest(root / name) == value for name, value in tools.items()),
        "native facts inputs or verification tools changed",
    )
    output.mkdir()
    document_data = (document.to_json() + "\n").encode()
    (output / "ScaleBodyBaseline.StrictDocument.json").write_bytes(document_data)
    require(
        len(document_data) <= 64 * 1024 * 1024,
        "decoded document exceeds bounded artifact size",
    )
    compressed = gzip.compress(document_data, mtime=0)
    require(
        compressed[3] & 8 == 0 and compressed[4:8] == bytes(4),
        "gzip filename or mtime is not deterministic",
    )
    with gzip.GzipFile(fileobj=io.BytesIO(compressed)) as stream:
        inflated = stream.read(64 * 1024 * 1024 + 1)
    require(
        len(inflated) <= 64 * 1024 * 1024 and inflated == document_data,
        "bounded decoded document gzip roundtrip differs",
    )
    require(
        CadDocument.from_json(inflated.decode()) == document,
        "typed compressed document roundtrip differs",
    )
    (output / "ScaleBodyBaseline.StrictDocument.json.gz").write_bytes(compressed)
    report = {
        "schema": 1,
        "stage": "bounded strict baseline read and exact ACT edit refusal; no complete Scale feature qualification",
        "accepted_base_revision": custody["accepted_base_revision"],
        "source_custody_sha256": hashlib.sha256(custody_raw).hexdigest(),
        "complete_snapshot_files": len(initial),
        "loaded_reader_and_data_files": len(source_pins),
        "reader_sources": source_pins,
        "production_overlays": custody["production_overlays"],
        "test_overlays": custody["test_overlays"],
        "tools": tools,
        "native_truth_sha256": hashlib.sha256(truth_raw).hexdigest(),
        "native_report": truth["native_report"],
        "inputs": data,
        "strict_baselines": 1,
        "strict_edited_archives_admitted": 0,
        "native_comparisons": checks,
        "legacy_partial_comparisons": 114,
        "legacy_partial_comparisons_all_passed": True,
        "legacy_tool_sha256": legacy_hash,
        "repeat_public_decode_and_json_native_state_roundtrip_exact": True,
        "baseline_document_sha256": hashlib.sha256(document_data).hexdigest(),
        "baseline_document_gzip_sha256": hashlib.sha256(compressed).hexdigest(),
        "baseline_document_bytes": len(document_data),
        "baseline_document_gzip_bytes": len(compressed),
        "gzip_mtime": 0,
        "gzip_filename": "",
        "bounded_artifact_decode_limit": 64 * 1024 * 1024,
        "edited_refusal": refusal,
        "edited_retained_tails": tails,
        "native_calls": 0,
        "completed_features": 0,
        "writer_qualification": False,
        "remaining": [
            "ACT tail semantics",
            "same-family holdouts",
            "nonuniform factors and other center/input/history profiles",
            "native writing and vendor conversion acceptance",
        ],
    }
    (output / "StrictSemanticReport.json").write_bytes(encode(report))
    (output / "SourcePins.json").write_bytes(
        encode(
            {
                "files": source_pins,
                "source_custody_sha256": report["source_custody_sha256"],
                "complete_initial_snapshot_guarded": True,
            }
        )
    )
    print(
        json.dumps(
            {
                "report_sha256": digest(output / "StrictSemanticReport.json"),
                "document_sha256": report["baseline_document_sha256"],
                "strict_native_comparisons": len(checks),
                "legacy_comparisons": 114,
                "loaded_reader_and_data_files": len(source_pins),
                "completed_features": 0,
            }
        )
    )


if __name__ == "__main__":
    main()
