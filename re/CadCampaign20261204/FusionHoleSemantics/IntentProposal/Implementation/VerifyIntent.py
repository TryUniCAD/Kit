import argparse
import gzip
import hashlib
import io
import json
from pathlib import Path
import sys


def digest(value):
    return hashlib.sha256(value).hexdigest()


def encode(value):
    return (
        json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n"
    ).encode()


def require(value, message):
    if not value:
        raise ValueError(message)


def check(checks, sample, mode, field, actual, expected):
    require(
        actual == expected,
        "Hole native comparison differs: " + sample + " " + mode + " " + field,
    )
    checks.append(
        {
            "file": sample,
            "mode": mode,
            "field": field,
            "actual": actual,
            "expected": expected,
            "passed": True,
        }
    )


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
        "choose unused external intent verification output",
    )
    custody_raw = (reader / "SourceCustody.json").read_bytes()
    custody = json.loads(custody_raw)
    initial = custody["files"]
    require(
        all(
            digest((reader / name).read_bytes()) == value
            for name, value in initial.items()
        ),
        "frozen complete source differs before verification",
    )
    stage = (
        root
        / "re/CadCampaign20261204/FusionHoleSemantics/IntentProposal/Implementation"
    )
    truth_path = stage.parent.parent / "NativeTruth.json"
    getter_path = stage.parent / "Native/GetterCorrelation.json"
    truth_raw, getter_raw = truth_path.read_bytes(), getter_path.read_bytes()
    truth, getter = json.loads(truth_raw), json.loads(getter_raw)
    require(
        getter["comparison_groups"] == 132
        and all(row["equal"] for row in getter["checks"])
        and getter["completed_features"] == 0,
        "independent getter facts are not qualified as recorded",
    )
    getter_facts = {row["file"]: row for row in getter["facts"]}
    data = {
        row["path"]: digest((root / row["path"]).read_bytes()) for row in truth["cases"]
    }
    require(
        len(data) == 3
        and all(data[row["path"]] == row["sha256"] for row in truth["cases"]),
        "three native archive identities differ",
    )
    tools = {
        path.relative_to(root).as_posix(): digest(path.read_bytes())
        for path in stage.glob("*.py")
    }
    sys.path[:0] = [str(reader / "src"), str(reader)]
    from tests.Convert.FusionRead import OpenResearch
    from interchange.document.Models.DocumentModel import CadDocument
    from interchange.Enums.EnumFeatures import BooleanOp, FeatureKind
    from interchange.Features.FeatureBoundHole import BoundHole
    from interchange.Features.BoundHoleValues import GetHoleValues

    checks = []
    documents = {}
    summaries = []
    for case in truth["cases"]:
        path = root / case["path"]
        facts = getter_facts[path.name]
        native = case["definition"]
        for include in (False, True):
            mode = "full" if include else "design_only"
            document = OpenResearch(path, IncludeBrep=include, StrictMode=False)
            document.AssertValid()
            require(
                document == OpenResearch(path, IncludeBrep=include, StrictMode=False),
                "repeat public decode differs",
            )
            require(
                CadDocument.from_json(document.to_json()) == document,
                "typed neutral JSON roundtrip differs",
            )
            feature = document.feature_timeline[-1]
            require(
                isinstance(feature.definition, BoundHole),
                "actual source has no bound Hole intent",
            )
            definition = feature.definition
            parameters = {row.id: row for row in document.parameters}
            selections = {row.id: row for row in document.selections}
            values = GetHoleValues(feature, definition, parameters, selections)
            check(
                checks,
                path.name,
                mode,
                "diameter_mm",
                values[0],
                native["parameters"]["diameter_mm"]["value_internal"] * 10,
            )
            check(
                checks,
                path.name,
                mode,
                "depth_mm",
                values[1],
                native["parameters"]["hole_depth_mm"]["value_internal"] * 10,
            )
            check(
                checks,
                path.name,
                mode,
                "tip_radians",
                values[2],
                native["tip_angle"]["value_internal"],
            )
            check(
                checks,
                path.name,
                mode,
                "point_mm",
                [values[3].x, values[3].y, values[3].z],
                native["position_mm"],
            )
            check(
                checks,
                path.name,
                mode,
                "physical_drilling_direction",
                [values[4].x, values[4].y, values[4].z],
                native["direction"],
            )
            check(
                checks,
                path.name,
                mode,
                "getter_point_mm",
                [values[3].x, values[3].y, values[3].z],
                facts["point_mm"],
            )
            check(
                checks,
                path.name,
                mode,
                "getter_physical_drilling_direction",
                [values[4].x, values[4].y, values[4].z],
                facts["physical_drilling_direction"],
            )
            check(
                checks,
                path.name,
                mode,
                "history_names",
                [row.name for row in document.feature_timeline],
                case["feature_history"],
            )
            check(checks, path.name, mode, "hole_kind", feature.kind, FeatureKind.KHole)
            check(
                checks,
                path.name,
                mode,
                "cut_operation",
                feature.operation,
                BooleanOp.KCutOperation,
            )
            check(
                checks,
                path.name,
                mode,
                "end_condition",
                definition.EndCondition,
                facts["end_condition"],
            )
            check(
                checks,
                path.name,
                mode,
                "position_mode",
                definition.PositionMode,
                facts["position_mode"],
            )
            check(
                checks, path.name, mode, "partial_body_count", len(document.bodies), 0
            )
            check(
                checks,
                path.name,
                mode,
                "current_brep_absent",
                document.brep is None,
                True,
            )
            check(
                checks,
                path.name,
                mode,
                "no_invented_outputs",
                feature.OutputBodyIds,
                (),
            )
            check(
                checks,
                path.name,
                mode,
                "native_archive_retained_exactly",
                len(document.brep_payloads) == 1
                and document.brep_payloads[0].data == path.read_bytes(),
                True,
            )
            check(
                checks,
                path.name,
                mode,
                "read_only_marker",
                document.metadata["fusion.read_only"],
                True,
            )
            check(
                checks,
                path.name,
                mode,
                "retained_diagnostics",
                sorted(row.code for row in document.diagnostics),
                [
                    "fusion.assembly.unsupported",
                    "fusion.extrude.body_unsupported",
                    "fusion.history.partial",
                ],
            )
            for field, identity in [
                ("diameter_mm", definition.DiameterParameterId),
                ("hole_depth_mm", definition.DepthParameterId),
                ("tip_angle", definition.TipAngleParameterId),
            ]:
                parameter = parameters[identity]
                observed = (
                    native["tip_angle"]
                    if field == "tip_angle"
                    else native["parameters"][field]
                )
                check(
                    checks,
                    path.name,
                    mode,
                    field + ".internal_value",
                    parameter.value.value,
                    observed["value_internal"],
                )
                check(
                    checks,
                    path.name,
                    mode,
                    field + ".preserved_unit",
                    parameter.value.unit,
                    "rad" if field == "tip_angle" else "cm",
                )
                check(
                    checks,
                    path.name,
                    mode,
                    field + ".name",
                    parameter.name,
                    observed["name"],
                )
                check(
                    checks,
                    path.name,
                    mode,
                    field + ".owner",
                    parameter.owner_id,
                    feature.id,
                )
                check(
                    checks,
                    path.name,
                    mode,
                    field + ".expression",
                    parameter.expression.source,
                    observed["expression"],
                )
                check(
                    checks,
                    path.name,
                    mode,
                    field + ".dependencies",
                    [
                        parameters[identity].name
                        for identity in parameter.expression.parameter_ids
                    ],
                    observed["dependencies"],
                )
            body = selections[definition.BodySelectionIds[0]]
            support = selections[definition.SupportSelectionId]
            point = selections[definition.PositionSelectionId]
            source = next(
                row
                for row in document.feature_timeline
                if row.id == body.query["source_feature_id"]
            )
            check(
                checks,
                path.name,
                mode,
                "source_feature_name",
                source.name,
                case["feature_history"][-2],
            )
            check(
                checks,
                path.name,
                mode,
                "source_lineage",
                feature.input_feature_ids,
                (source.id,),
            )
            check(
                checks,
                path.name,
                mode,
                "historical_body_role",
                body.query["kind"],
                "historical_body",
            )
            check(
                checks,
                path.name,
                mode,
                "historical_face_role",
                support.query["kind"],
                "historical_face",
            )
            check(
                checks,
                path.name,
                mode,
                "nonassociative_point_role",
                point.query["kind"],
                "point_on_historical_face",
            )
            check(
                checks,
                path.name,
                mode,
                "same_source_body_recipe_state",
                body.query["source_body_identity"]
                == support.query["source_body_identity"]
                == point.query["source_body_identity"],
                True,
            )
            check(
                checks,
                path.name,
                mode,
                "frame_support_normal",
                [
                    support.query["frame"].z_axis.x,
                    support.query["frame"].z_axis.y,
                    support.query["frame"].z_axis.z,
                ],
                facts["source_support_axis"],
            )
            api_origin = facts["actual_api_plane_origin_mm"]
            frame = support.query["frame"]
            incidence = sum(
                (api_origin[index] - getattr(frame.origin, axis))
                * getattr(frame.z_axis, axis)
                for index, axis in enumerate("xyz")
            )
            check(
                checks,
                path.name,
                mode,
                "api_plane_origin_incidence",
                abs(incidence) <= 1e-8,
                True,
            )
            if include:
                raw = (document.to_json() + "\n").encode()
                require(
                    len(raw) <= 64 * 1024 * 1024,
                    "partial decoded document exceeds64MiB bound",
                )
                compressed = gzip.compress(raw, mtime=0)
                require(
                    compressed[3] & 8 == 0 and compressed[4:8] == bytes(4),
                    "gzip filename/mtime nondeterministic",
                )
                with gzip.GzipFile(fileobj=io.BytesIO(compressed)) as stream:
                    inflated = stream.read(64 * 1024 * 1024 + 1)
                require(
                    inflated == raw
                    and CadDocument.from_json(inflated.decode()) == document,
                    "bounded gzip/typed document roundtrip differs",
                )
                documents[path.stem + ".PartialDocument.json.gz"] = compressed
                summaries.append(
                    {
                        "file": path.name,
                        "source_sha256": case["sha256"],
                        "current_geometry_qualified": False,
                        "definition": "BoundHole",
                        "name": feature.name,
                        "source_name": source.name,
                        "diameter_mm": values[0],
                        "depth_mm": values[1],
                        "tip_radians": values[2],
                        "point_mm": [values[3].x, values[3].y, values[3].z],
                        "physical_drilling_direction": [
                            values[4].x,
                            values[4].y,
                            values[4].z,
                        ],
                        "stored_support_origin_mm": [
                            frame.origin.x,
                            frame.origin.y,
                            frame.origin.z,
                        ],
                        "api_support_origin_mm": api_origin,
                        "neutral_body_count": 0,
                        "uncompressed_document_sha256": digest(raw),
                        "uncompressed_document_bytes": len(raw),
                        "compressed_document_sha256": digest(compressed),
                        "compressed_document_bytes": len(compressed),
                    }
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
    pins = {name: initial[name] for name in sorted(loaded)}
    require(
        all(
            digest((reader / name).read_bytes()) == value
            for name, value in initial.items()
        )
        and (reader / "SourceCustody.json").read_bytes() == custody_raw,
        "complete frozen source changed during verification",
    )
    require(
        all(
            digest((root / name).read_bytes()) == value
            for name, value in custody["live_candidate_paths"].items()
        ),
        "live approved candidate differs from frozen stage",
    )
    require(
        truth_path.read_bytes() == truth_raw
        and getter_path.read_bytes() == getter_raw
        and all(
            digest((root / name).read_bytes()) == value for name, value in data.items()
        )
        and all(
            digest((root / name).read_bytes()) == value for name, value in tools.items()
        ),
        "native facts/input/verification tools changed",
    )
    report = {
        "schema": 1,
        "stage": "partial native Hole bound intent only",
        "accepted_base_revision": custody["accepted_base_revision"],
        "source_custody_sha256": digest(custody_raw),
        "loaded_reader_and_data_files": len(pins),
        "complete_initial_snapshot_guarded": True,
        "native_truth_sha256": digest(truth_raw),
        "getter_facts_sha256": digest(getter_raw),
        "tools": tools,
        "input_archives": data,
        "public_mode_reads": 6,
        "repeat_reads": 6,
        "typed_roundtrips": 6,
        "comparison_groups": len(checks),
        "checks": checks,
        "summaries": summaries,
        "native_calls": 0,
        "strict_admission": False,
        "writer_qualification": False,
        "current_body_projection": "unqualified",
        "completed_features": 0,
        "remaining": [
            "wholegraph/auxiliary schema closure",
            "periodic vertex opcode2",
            "ACT tails",
            "heldouts",
            "other placement/termination/direction profiles",
            "current body and donor-free native writer/conversion acceptance",
        ],
    }
    output.mkdir()
    for name, value in documents.items():
        (output / name).write_bytes(value)
    (output / "IntentReport.json").write_bytes(encode(report))
    (output / "SourcePins.json").write_bytes(
        encode(
            {
                "schema": 1,
                "files": pins,
                "source_custody_sha256": digest(custody_raw),
                "full_source_snapshot_count": len(initial),
                "production_overlays": custody["production_overlays"],
                "test_overlays": custody["test_overlays"],
                "shared_stage_isolation": custody["shared_stage_isolation"],
            }
        )
    )
    print(
        json.dumps(
            {
                "report_sha256": digest((output / "IntentReport.json").read_bytes()),
                "source_pins_sha256": digest((output / "SourcePins.json").read_bytes()),
                "public_mode_reads": 6,
                "comparison_groups": len(checks),
                "documents": len(documents),
                "completed_features": 0,
            }
        )
    )


if __name__ == "__main__":
    main()
