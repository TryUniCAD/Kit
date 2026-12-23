import argparse
import ast
from hashlib import sha256
import json
from pathlib import Path
import sys


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def require(value, message):
    if not value:
        raise ValueError(message)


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
        "choose unused external proposal audit output",
    )
    custody_raw = (reader / "SourceCustody.json").read_bytes()
    custody = json.loads(custody_raw)
    initial = custody["files"]
    require(
        custody["revision"] == "501af185c4a3a3d8ab0086caa4307baf06a88760"
        and all(digest(reader / name) == value for name, value in initial.items()),
        "original frozen Hole source differs",
    )
    previous_indexes = [
        "re/CadCampaign20261204/FusionHoleSemantics/ArtifactIndex.json",
        "re/CadCampaign20261204/FusionActTail/OwnerBoundary/ArtifactIndex.json",
        "re/CadCampaign20261204/FusionActTail/Admission/ArtifactIndex.json",
        "re/CadCampaign20261204/FusionScaleSemantics/StrictGate/OwnedFiles.json",
    ]
    prior = {}
    prior_files = {}
    for name in previous_indexes:
        path = root / name
        index = json.loads(path.read_bytes())
        require(
            all(digest(root / key) == value for key, value in index["files"].items()),
            "previous packet differs: " + name,
        )
        prior[name] = digest(path)
        prior_files.update(index["files"])
    stage = root / "re/CadCampaign20261204/FusionHoleSemantics/IntentProposal"
    tool_hash = digest(Path(__file__))
    truth_path = stage.parent / "NativeTruth.json"
    truth = json.loads(truth_path.read_bytes())
    old_report_path = stage.parent / "Evidence/Report.json"
    old_report = json.loads(old_report_path.read_bytes())
    truth_hash = digest(truth_path)
    report_hash = digest(old_report_path)
    current_models = [
        "src/interchange/Features/FeatureKinds.py",
        "src/interchange/Features/FeatureBoundScale.py",
        "src/interchange/Features/BoundScaleValues.py",
        "src/interchange/Features/DistanceParam.py",
        "src/interchange/geometry/Models/Selection.py",
        "src/interchange/document/Validation/BoundDefErrors.py",
        "src/interchange/document/Validation/DocumentDefValidate.py",
        "src/interchange/__init__.py",
        "src/convert/Formats/Fusion/DocumentRead.py",
        "src/convert/Formats/Fusion/HistoryProjection.py",
        "src/convert/Formats/Fusion/FeatureLabels.py",
    ]
    models = {name: digest(root / name) for name in current_models}
    tree = ast.parse((root / current_models[0]).read_text())
    hole_class = next(
        node
        for node in tree.body
        if isinstance(node, ast.ClassDef) and node.name == "HoleFeature"
    )
    model_fields = [
        node.target.id
        for node in hole_class.body
        if isinstance(node, ast.AnnAssign) and isinstance(node.target, ast.Name)
    ]
    require(
        model_fields == ["diameter", "depth", "end_condition"],
        "existing Hole model boundary changed",
    )
    sys.path[:0] = [str(reader / "src")]
    from convert.Formats.Fusion.DocumentRead import ReadFusionDoc
    from convert.Formats.Fusion.DocumentCodec.ReadDocument import ReadDocument
    from convert.adapters.Fusion.Native.Graph.BuildGraph import BuildGraph
    from convert.adapters.Fusion.Native.Graph.GraphValues import (
        SeriesItems,
        PointCoords,
    )

    rows = []
    inputs = {}
    for case in truth["cases"]:
        path = root / case["path"]
        inputs[case["path"]] = digest(path)
        require(inputs[case["path"]] == case["sha256"], "native Hole archive differs")
        saved = next(row for row in old_report["cases"] if row["path"] == case["path"])
        decoded = saved["decoded"]
        require(
            saved["repeat_identical"]
            and all(row["equal"] for row in decoded["checks"]),
            "prior native correlation not complete",
        )
        model = ReadDocument(path.read_bytes())
        graph = BuildGraph(model)
        feature = graph.OneClass("DcHoleFeature")
        origin = graph.Resolve(SeriesItems(feature.Fields["rDRMultipleOrigins"])[0])
        vector = graph.Resolve(feature.Fields["rDRNormal"])
        document = ReadFusionDoc(path.read_bytes())
        require(
            document == ReadFusionDoc(path.read_bytes()),
            "partial reader repeat differs",
        )
        step = next(
            value
            for value in document.feature_timeline
            if value.provenance is not None
            and value.provenance.native_id == str(feature.ObjectId)
        )
        support = decoded["support"]
        params = []
        for chain in decoded["parameter_chains"]:
            parameter = graph.Nodes[(0, chain["model_parameter_id"])]
            match = next(
                value
                for value in document.parameters
                if value.provenance is not None
                and value.provenance.native_id == str(parameter.ObjectId)
            )
            require(
                match.owner_id == step.id
                and match.id in step.parameter_ids
                and match.value.value == chain["stored_internal_value"],
                "current partial binding identity or exact value differs",
            )
            params.append(
                {
                    "role": chain["role"],
                    "field": chain["field"],
                    "typed_binding_id": chain["binding_id"],
                    "typed_parameter_id": chain["model_parameter_id"],
                    "neutral_parameter_id": match.id,
                    "neutral_owner_id": match.owner_id,
                    "unit": match.value.unit,
                    "kind": match.value.kind.value,
                    "value_internal": match.value.value,
                    "expression": match.expression.source,
                    "neutral_dependency_ids": list(match.expression.parameter_ids),
                    "expected_native_dependencies": (
                        case["definition"]["tip_angle"]["dependencies"]
                        if chain["role"] == "tip_angle"
                        else case["definition"]["parameters"][chain["role"]][
                            "dependencies"
                        ]
                    ),
                }
            )
        definition = case["definition"]
        require(
            "hole_position_definition" not in definition
            and "position_definition" not in definition
            and "point_association" not in definition,
            "new getter evidence exists; reevaluate missing association proof",
        )
        rows.append(
            {
                "path": case["path"],
                "sha256": case["sha256"],
                "feature": {
                    "native_id": feature.ObjectId,
                    "native_name": feature.Fields["featureUserName"],
                    "current_neutral_id": step.id,
                    "current_neutral_kind": step.kind.value,
                    "current_neutral_name": step.name,
                    "current_neutral_definition": type(step.definition).__name__,
                    "current_body_count": len(document.bodies),
                    "current_brep_present": document.brep is not None,
                    "retained_diagnostics": [
                        value.code for value in document.diagnostics
                    ],
                },
                "parameters": params,
                "support_identity": {
                    key: support[key]
                    for key in [
                        "component_id",
                        "source_body_id",
                        "body_id",
                        "seed_feature_id",
                        "seed_operation_id",
                        "body_uuid",
                        "body_entity_tag",
                        "body_tag",
                        "history_part",
                        "start_state",
                        "end_state",
                        "recipe_id",
                    ]
                },
                "selected_face": support["selected_face"],
                "stored_point_ref_type": origin.Fields["refType"],
                "stored_point_internal_cm": list(PointCoords(origin.Fields["point3d"])),
                "physical_start_mm": decoded["position_mm"],
                "support_plane_origin_mm": support["selected_face"][
                    "stored_plane_origin_mm"
                ],
                "support_outward_normal": support["selected_face"]["outward_normal"],
                "stored_support_axis": decoded["stored_support_axis"],
                "physical_drilling_direction": decoded["physical_cut_direction"],
                "measured_default_direction": definition["default_direction"],
                "guarded_observed_controls": decoded["controls"],
                "native_position_definition_getter_measured": False,
                "point_association": {
                    "status": "not found",
                    "reason": "actual saved PointHolePositionDefinition.point type was not measured; no association claim from historical authoring calls",
                },
                "reused_native_comparison_groups": len(decoded["checks"]),
                "strict_document_qualified": False,
            }
        )
    loaded = {
        Path(module.__file__).resolve().relative_to(reader).as_posix()
        for module in list(sys.modules.values())
        if getattr(module, "__file__", None)
        and Path(module.__file__).resolve().is_relative_to(reader / "src")
    }
    loaded.update(
        name
        for name in initial
        if name.startswith("src/convert/Formats/Fusion/") and not name.endswith(".py")
    )
    require(
        all(digest(reader / name) == value for name, value in initial.items())
        and (reader / "SourceCustody.json").read_bytes() == custody_raw,
        "frozen source changed",
    )
    require(
        all(
            digest(root / name) == value
            for name, value in {**prior_files, **prior, **models, **inputs}.items()
        )
        and digest(truth_path) == truth_hash
        and digest(old_report_path) == report_hash
        and digest(Path(__file__)) == tool_hash,
        "proposal input prior packet tool or current model source changed",
    )
    report = {
        "schema": 1,
        "stage": "read-only neutral Hole intent proposal audit; no production projection",
        "frozen_reader_revision": custody["revision"],
        "frozen_custody_sha256": sha256(custody_raw).hexdigest(),
        "initial_source_files_guarded": len(initial),
        "loaded_reader_and_format_data": {
            name: initial[name] for name in sorted(loaded)
        },
        "current_model_and_composition_source_pins": models,
        "tool_sha256": tool_hash,
        "prior_indexes_unchanged": prior,
        "native_truth_sha256": truth_hash,
        "prior96_group_report_sha256": report_hash,
        "current_hole_model_fields": model_fields,
        "cases": rows,
        "total_reused_native_groups": sum(
            row["reused_native_comparison_groups"] for row in rows
        ),
        "source_archive_files": len(rows),
        "current_literal_hole_definition_sufficient": False,
        "new_native_getter_facts": 0,
        "production_changes": 0,
        "native_calls": 0,
        "completed_features": 0,
    }
    output.mkdir()
    raw = (
        json.dumps(report, sort_keys=True, indent=2, allow_nan=False) + "\n"
    ).encode()
    (output / "IntentAudit.json").write_bytes(raw)
    print(
        json.dumps(
            {
                "report_sha256": sha256(raw).hexdigest(),
                "files": len(rows),
                "reused_native_groups": report["total_reused_native_groups"],
                "new_native_getter_facts": 0,
                "native_calls": 0,
                "completed_features": 0,
            }
        )
    )


if __name__ == "__main__":
    main()
