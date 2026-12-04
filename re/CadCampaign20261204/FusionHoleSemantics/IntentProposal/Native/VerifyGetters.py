import argparse
import ast
import base64
from hashlib import sha256
import json
from math import isclose, isfinite
from pathlib import Path


def require(value, message):
    if not value:
        raise ValueError(message)


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def encode(value):
    return (
        json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n"
    ).encode()


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--root", type=Path, required=True)
    parser.add_argument("--report", type=Path, required=True)
    parser.add_argument("--receipt", type=Path, required=True)
    parser.add_argument("--wrapper", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    root, output = args.root.resolve(), args.output.resolve()
    require(
        not output.exists() and not output.is_relative_to(root),
        "choose unused external native correlation output",
    )
    stage = root / "re/CadCampaign20261204/FusionHoleSemantics/IntentProposal"
    probe = stage / "ProbeHoleGetters.py"
    paths = [
        args.report.resolve(),
        args.receipt.resolve(),
        args.wrapper.resolve(),
        probe,
        stage / "ApiSources.json",
        stage.parent / "NativeTruth.json",
        stage.parent / "Evidence/Report.json",
        root / "re/automation/CaptureTools/Catalogue/Fusion/VerifyReport.py",
        Path(__file__).resolve(),
    ]
    pins = {str(path): digest(path) for path in paths}
    require(
        digest(probe)
        == "0210d4a7eb4f64bdbb9ad780a457ce2d6ef17290803c8a4ce0194806c8160566",
        "reviewed probe differs",
    )
    require(
        digest(args.report)
        == "852efd843cd4b8d5e189660fefafcec048fef6e4935c0602bebe2255c3463a66",
        "root admitted raw getter report differs",
    )
    report, receipt = json.loads(args.report.read_bytes()), json.loads(
        args.receipt.read_bytes()
    )
    require(
        receipt["report_sha256"] == digest(args.report)
        and receipt["script_sha256"] == digest(probe)
        and receipt["status"] == report["status"] == "complete"
        and receipt["native_capture_complete"] is True
        and not receipt["strict_decode_qualified"],
        "native getter receipt differs",
    )
    require(
        report["errors"] == []
        and report["all_timeline_markers_restored"] is True
        and len(report["stages"]) == 3
        and report["save_calls"]
        == report["export_calls"]
        == report["native_model_setters"]
        == 0
        and report["application_build"] == "2706.1.17"
        and report["process"]["pid"] == 6284
        and report["process"]["start_unix_seconds"] == 1796418210.4023952,
        "native process scope or preservation evidence differs",
    )
    tree = ast.parse(probe.read_bytes())
    constants = {
        n.targets[0].id: ast.literal_eval(n.value)
        for n in tree.body
        if isinstance(n, ast.Assign)
        and isinstance(n.targets[0], ast.Name)
        and n.targets[0].id in ("INPUTS", "PINS")
    }
    require(
        all(
            report["pins"][name] == value and digest(root / name) == value
            for name, value in constants["PINS"].items()
        ),
        "native helper pins differ",
    )
    verifier_path = root / "re/automation/CaptureTools/Catalogue/Fusion/VerifyReport.py"
    require(
        digest(verifier_path)
        == "39965c05a906f111fcceb8b32d281a146827ebf6195077e938faa057b78886be",
        "canonical control verifier differs",
    )
    module = ast.parse(verifier_path.read_bytes())
    function = next(
        n
        for n in module.body
        if isinstance(n, ast.FunctionDef) and n.name == "VerifyControls"
    )
    namespace = {"isclose": isclose, "isfinite": isfinite}
    exec(
        compile(
            ast.Module(body=[function], type_ignores=[]), str(verifier_path), "exec"
        ),
        namespace,
    )
    namespace["VerifyControls"](report)
    wrapper_tree = ast.parse(args.wrapper.read_bytes())
    module_literals = []
    for node in ast.walk(wrapper_tree):
        if (
            isinstance(node, ast.Call)
            and isinstance(node.func, ast.Attribute)
            and node.func.attr == "b64decode"
            and node.args
            and isinstance(node.args[0], ast.Constant)
            and isinstance(node.args[0].value, str)
        ):
            value = base64.b64decode(node.args[0].value, validate=True)
            if value == probe.read_bytes():
                module_literals.append(sha256(value).hexdigest())
    require(
        module_literals == [digest(probe)],
        "actual wrapper does not contain exactly the reviewed authored probe",
    )
    truth = json.loads((stage.parent / "NativeTruth.json").read_bytes())
    prior = json.loads((stage.parent / "Evidence/Report.json").read_bytes())
    require(
        report["inputs"]
        == constants["INPUTS"]
        == {Path(row["path"]).name: row["sha256"] for row in truth["cases"]},
        "actual native input roster differs",
    )
    checks = []
    facts = []

    def check(file, field, actual, expected):
        require(actual == expected, "getter correlation differs: " + file + "/" + field)
        checks.append(
            {
                "file": file,
                "field": field,
                "actual": actual,
                "expected": expected,
                "equal": True,
            }
        )

    for row in report["stages"]:
        name, observed = row["file"], row["observed"]
        decoded = next(
            c["decoded"] for c in prior["cases"] if Path(c["path"]).name == name
        )
        native = next(
            c["definition"] for c in truth["cases"] if Path(c["path"]).name == name
        )
        support = decoded["support"]["selected_face"]
        after, before = observed["at_end"], observed["before_hole"]
        check(name, "input_sha256", row["sha256"], constants["INPUTS"][name])
        check(name, "stage_complete", row["status"], "complete")
        check(
            name,
            "timeline_markers",
            [
                observed["original_timeline_marker"],
                before["timeline_marker"],
                observed["timeline_marker_restored"],
            ],
            [3, 2, 3],
        )
        for moment, value in [
            ("after", after["position_definition"]),
            ("before", before["position_definition"]),
        ]:
            for field, expected in [
                (
                    "position_definition_object_type",
                    "adsk::fusion::PointHolePositionDefinition",
                ),
                ("point_object_type", "adsk::core::Point3D"),
                ("point_is_point3d", True),
                ("point_is_brep_vertex", False),
                ("planar_entity_object_type", "adsk::fusion::BRepFace"),
                ("support_face_is_param_reversed", False),
            ]:
                check(name, moment + "." + field, value[field], expected)
            check(
                name,
                moment + ".point_mm",
                [x * 10 for x in value["definition_point_internal_cm"]],
                decoded["position_mm"],
            )
            check(
                name,
                moment + ".outward_normal",
                value["support_face_outward_normal"],
                support["outward_normal"],
            )
            incidence = sum(
                (x * 10 - y) * n
                for x, y, n in zip(
                    value["support_plane_origin_internal_cm"],
                    support["stored_plane_origin_mm"],
                    support["outward_normal"],
                    strict=True,
                )
            )
            require(
                abs(incidence) <= 1e-8,
                "API plane origin is not incident on stored selected plane",
            )
            check(name, moment + ".plane_incidence_within_1e8mm", True, True)
        check(
            name,
            "default_direction",
            after["is_default_direction"],
            native["default_direction"],
        )
        check(
            name,
            "physical_direction",
            after["hole_direction"],
            decoded["physical_cut_direction"],
        )
        check(
            name,
            "physical_direction_opposes_support",
            after["hole_direction"],
            [-x for x in support["outward_normal"]],
        )
        check(
            name,
            "physical_position_mm",
            [x * 10 for x in after["hole_position_internal_cm"]],
            decoded["position_mm"],
        )
        check(
            name,
            "support_perimeter_before_after",
            [
                before["position_definition"]["support_face_edge_count"],
                after["position_definition"]["support_face_edge_count"],
            ],
            [4, 5],
        )
        for field, expected in [
            ("participant_count", 1),
            ("support_body_matches_participant", True),
            ("support_body_matches_seed", True),
            ("support_face_matches_seed_end_count", 1),
            ("support_face_matches_seed_start_count", 0),
        ]:
            check(name, "before." + field, before[field], expected)
        expected_edges = {
            tuple(sorted((tuple(a), tuple(b))))
            for a, b in zip(
                support["boundary_mm"],
                support["boundary_mm"][1:] + support["boundary_mm"][:1],
                strict=True,
            )
        }
        actual_edges = {
            tuple(
                sorted(
                    (
                        tuple(x * 10 for x in edge["start_internal_cm"]),
                        tuple(x * 10 for x in edge["end_internal_cm"]),
                    )
                )
            )
            for edge in before["source_face_edge_endpoints"]
        }
        check(
            name,
            "source_perimeter_incidence",
            sorted(actual_edges),
            sorted(expected_edges),
        )
        for role, original in [
            ("diameter", native["parameters"]["diameter_mm"]),
            ("depth", native["parameters"]["hole_depth_mm"]),
            ("tip_angle", native["tip_angle"]),
        ]:
            for field in ("name", "unit", "expression", "value_internal"):
                check(name, role + "." + field, after[role][field], original[field])
        facts.append(
            {
                "file": name,
                "sha256": row["sha256"],
                "position_mode": "non_associative_point",
                "point_mm": decoded["position_mm"],
                "source_support_axis": decoded["stored_support_axis"],
                "physical_drilling_direction": decoded["physical_cut_direction"],
                "end_condition": "blind",
                "native_extent_type": after["extent_object_type"],
                "support_identity": "actual predecessor end face of sole source/participant body, resolved by API entity identity at correct marker; matched to independently closed saved recipe",
                "support_edges_before_after": [4, 5],
                "stored_plane_origin_mm": support["stored_plane_origin_mm"],
                "actual_api_plane_origin_mm": [
                    x * 10
                    for x in before["position_definition"][
                        "support_plane_origin_internal_cm"
                    ]
                ],
                "raw_diameter_internal_cm": after["diameter"]["value_internal"],
                "raw_depth_internal_cm": after["depth"]["value_internal"],
                "raw_tip_radians": after["tip_angle"]["value_internal"],
                "full_native_feature_qualified": False,
            }
        )
    require(
        all(digest(Path(path)) == value for path, value in pins.items()),
        "native facts wrapper probe or reference evidence changed",
    )
    output.mkdir()
    result = {
        "schema": 1,
        "stage": "independently checked root-owned getter facts; no production/strict/BRep qualification",
        "tool_sha256": digest(Path(__file__)),
        "raw_report_sha256": digest(args.report),
        "raw_receipt_sha256": digest(args.receipt),
        "wrapper_sha256": digest(args.wrapper),
        "wrapper_published": False,
        "wrapper_contains_exact_authored_probe": True,
        "script_sha256": digest(probe),
        "canonical_control_verifier_sha256": digest(verifier_path),
        "both_unchanged_controls_verified": True,
        "source_inputs": constants["INPUTS"],
        "source_pins": constants["PINS"],
        "old96_group_report_sha256": digest(stage.parent / "Evidence/Report.json"),
        "api_sources_sha256": digest(stage / "ApiSources.json"),
        "checks": checks,
        "comparison_groups": len(checks),
        "facts": facts,
        "original_saved_cad_published": False,
        "native_dispatch_by_this_worker": False,
        "root_native_job_id": "227c32e6e04b626e83acf95a47939a09",
        "native_process": report["process"],
        "completed_features": 0,
        "unqualified": [
            "other positioning/flip/inside/termination/tip domains",
            "wholegraph/auxiliary and periodic vertex opcode2",
            "ACT tails",
            "heldouts",
            "native generation and conversion acceptance",
        ],
    }
    (output / "GetterCorrelation.json").write_bytes(encode(result))
    print(
        json.dumps(
            {
                "comparison_groups": len(checks),
                "facts": len(facts),
                "correlation_sha256": digest(output / "GetterCorrelation.json"),
                "wrapper_sha256": digest(args.wrapper),
                "native_dispatch_by_this_worker": False,
            }
        )
    )


if __name__ == "__main__":
    main()
