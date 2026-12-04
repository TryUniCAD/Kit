import argparse
import copy
from hashlib import sha256
import json
from math import isclose, isfinite
from pathlib import Path
import re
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


def near(actual, expected):
    if isinstance(expected, (list, tuple)):
        return (
            isinstance(actual, (list, tuple))
            and len(actual) == len(expected)
            and all(near(a, b) for a, b in zip(actual, expected, strict=True))
        )
    return (
        type(actual) in (float, int)
        and isfinite(actual)
        and isclose(actual, expected, rel_tol=1e-10, abs_tol=1e-7)
    )


def main():
    parser = argparse.ArgumentParser(
        description="Independently replay exact-five area/pose admission while preserving both raw failures and all tail refusals",
        allow_abbrev=False,
    )
    parser.add_argument(
        "--root", type=Path, default=Path(__file__).resolve().parents[4]
    )
    parser.add_argument("--capture-directory", type=Path, required=True)
    parser.add_argument("--area-directory", type=Path, required=True)
    parser.add_argument("--root-revalidation", type=Path, required=True)
    parser.add_argument("--remote-preservation", type=Path, required=True)
    parser.add_argument("--root-driver", type=Path, required=True)
    parser.add_argument("--pins", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    root, output = args.root.resolve(), args.output.resolve()
    require(
        not output.exists() and not output.is_relative_to(root),
        "choose unused external admission output",
    )
    scope_path = Path(__file__).with_name("InputScope.json")
    scope_raw = scope_path.read_bytes()
    scope = json.loads(scope_raw)
    require(
        scope["schema"] == 1
        and len(scope["exports"]) == 5
        and scope["tail_grammar_qualified"] is False,
        "unexpected bounded admission scope",
    )
    paths = {
        name: args.capture_directory / entry["file"]
        for name, entry in scope["evidence"].items()
        if name in ["capture_report", "capture_receipt", "initial_assessment"]
    }
    paths.update(
        area_report=args.area_directory / scope["evidence"]["area_report"]["file"],
        root_revalidation=args.root_revalidation,
        remote_preservation=args.remote_preservation,
        root_driver=args.root_driver,
    )
    for name, path in paths.items():
        require(
            path.is_file()
            and not path.is_symlink()
            and digest(path) == scope["evidence"][name]["sha256"],
            "evidence hash differs: " + name,
        )
    raw_capture = paths["capture_report"].read_bytes()
    raw_area = paths["area_report"].read_bytes()
    capture = json.loads(raw_capture)
    area = json.loads(raw_area)
    receipt = json.loads(paths["capture_receipt"].read_bytes())
    initial_failure = json.loads(paths["initial_assessment"].read_bytes())
    revalidated = json.loads(paths["root_revalidation"].read_bytes())
    remote = json.loads(paths["remote_preservation"].read_bytes())
    require(
        capture["status"] == "complete"
        and capture["errors"] == []
        and len(capture["stages"]) == 5,
        "original native capture is not complete",
    )
    require(
        receipt["native_capture_complete"] is True
        and receipt["report_sha256"] == sha256(raw_capture).hexdigest()
        and receipt["strict_decode_qualified"] is False,
        "original native capture receipt differs",
    )
    require(
        initial_failure["status"] == "failed"
        and initial_failure["errors"] == ["KeyError('surface_area_mm2')"],
        "original missing-area failure must remain exact",
    )
    require(
        area["status"] == "failed"
        and len(area["errors"]) == 1
        and area["errors"][0].endswith("KeyError: 'control'\n")
        and "control" not in area["pins"],
        "raw area report failure must remain unmodified",
    )
    control = capture["pins"]["control"]
    require(
        control["sha256"]
        == "09980af5a2c9e03e0fc9246ed0b20e796c8f5574c8838d255c85bdd08ea1aa9c",
        "unexpected predeclared capture control",
    )
    require(
        all(
            area[stage]["native_input"] == control
            for stage in ["healthy_control_before", "healthy_control_after"]
        ),
        "actual area-inspection control samples used different input",
    )
    require(
        all(
            area["pins"].get(name) == value
            for name, value in capture["pins"].items()
            if name != "control"
        ),
        "area/capture source pins differ",
    )
    require(
        area["source_revision"]
        == capture["source_revision"]
        == scope["source_revision"],
        "native source revision differs",
    )
    require(
        remote == revalidated["remote_preservation"]
        and remote["source_pins_unchanged"] is True
        and remote["input_package_preserved"] is True
        and remote["authored_script_present_in_executed_wrapper"] is True
        and remote["executed_wrapper_matches_report"] is True,
        "root-verified remote preservation proof differs",
    )
    require(
        remote["report_sha256"] == sha256(raw_area).hexdigest()
        and remote["executed_wrapper_sha256"]
        == area["script_sha256"]
        == scope["executed_area_wrapper_sha256"]
        and remote["authored_request_payload_sha256"]
        == scope["area_authored_script_sha256"],
        "executed wrapper/authored script association differs",
    )
    require(
        area["native_input_package_sha256"] == remote["input_package_sha256"],
        "native inspection package differs from preservation proof",
    )
    require(
        revalidated["status"] == "independently_revalidated_measurements"
        and revalidated["raw_failure_retained"] is True
        and revalidated["raw_measurements_altered"] is False
        and revalidated["native_capture_report_sha256"]
        == sha256(raw_capture).hexdigest()
        and revalidated["raw_inspection_report_sha256"] == sha256(raw_area).hexdigest(),
        "root independent result does not bind preserved raw observations",
    )
    require(
        capture["process"]["pid"] != area["process"]["pid"]
        and area["process"]["start_unix_seconds"] > capture["ended_unix_seconds"]
        and area["process"]["desktop_actor_verified"] is True
        and area["process"]["session_id"] == capture["process"]["session_id"] == 4,
        "area inspection was not the distinct later root-verified native process",
    )
    native_sources = {
        path.relative_to(root).as_posix(): digest(path)
        for path in (root / "re/automation").rglob("*")
        if path.is_file() and path.suffix in (".py", ".json")
    }
    verifier = root / "re/automation/CaptureTools/Catalogue/Fusion/VerifyReport.py"
    require(
        digest(verifier)
        == scope["canonical_control_verifier_sha256"]
        == capture["pins"][
            "re/automation/CaptureTools/Catalogue/Fusion/VerifyReport.py"
        ],
        "canonical control verifier source differs",
    )
    sys.path.insert(0, str(root / "re/automation"))
    from CaptureTools.Catalogue.Fusion.VerifyReport import VerifyControls

    require(
        Path(VerifyControls.__code__.co_filename).resolve() == verifier.resolve(),
        "imported a different canonical control verifier",
    )
    VerifyControls(capture)
    envelope = copy.deepcopy(area)
    envelope["pins"]["control"] = copy.deepcopy(control)
    VerifyControls(envelope)
    without_added_pin = copy.deepcopy(envelope)
    del without_added_pin["pins"]["control"]
    require(
        without_added_pin == area
        and envelope["status"] == "failed"
        and envelope["errors"] == area["errors"],
        "control envelope changed raw measurements or failure status",
    )
    require(
        len(area["cases"]) == len(remote["archives"]) == len(revalidated["cases"]) == 5,
        "independent measurement case census differs",
    )
    rows = []
    export_pins = {}
    for number, (actual, original, preserved, prior, entry) in enumerate(
        zip(
            area["cases"],
            capture["stages"],
            remote["archives"],
            revalidated["cases"],
            scope["exports"],
            strict=True,
        )
    ):
        require(
            original["archive"]["sha256"]
            == actual["sha256"]
            == preserved["sha256"]
            == prior["sha256"]
            == entry["sha256"]
            and preserved["preserved"] is True,
            "native export byte identity differs",
        )
        require(
            original["archive"]["file"]
            == actual["file"]
            == preserved["file"]
            == prior["file"]
            == entry["native_archive_file"],
            "native export association differs",
        )
        path = args.capture_directory / entry["file"]
        require(
            path.is_file()
            and not path.is_symlink()
            and digest(path) == entry["sha256"]
            and path.stat().st_size == entry["size_bytes"],
            "actual exported archive differs",
        )
        export_pins[entry["file"]] = entry["sha256"]
        require(
            actual["native_area_accuracy"] == "HighCalculationAccuracy"
            and near(actual["area_mm2"], 2800)
            and actual["saved_pose_parameter_match"] is True,
            "actual high-accuracy native area/pose check differs",
        )
        observation = actual["observed"]
        before = original["observed"]
        body = observation["bodies"][0]
        require(
            observation["body_count"] == 1
            and len(observation["bodies"]) == 1
            and body["solid"] is True
            and (body["faces"], body["edges"], body["vertices"]) == (6, 12, 8),
            "native cuboid topology differs",
        )
        require(
            observation["feature_tree"]
            and all(
                row["health"]["state"] == "healthy"
                and not row["suppressed"]
                and not row["rolled_back"]
                for row in observation["feature_tree"]
            ),
            "independent native feature health differs",
        )
        value = 1.0125 if number == 2 else 1.0
        expression = "10.125 mm" if number == 2 else "10 mm"
        require(
            actual["driver_value_internal"]
            == original["parameter"]["value_internal"]
            == value
            and actual["driver_expression"]
            == original["parameter"]["expression"]
            == expression,
            "exact native driving value/expression differs",
        )
        expected_bounds = [[value * 10, 0, 0], [value * 10 + 40, 20, 10]]
        expected_center = [value * 10 + 20, 10, 5]
        require(
            near(observation["volume_mm3"], 8000)
            and near(observation["center_of_mass_mm"], expected_center)
            and near(body["bounding_box_mm"], expected_bounds),
            "independent absolute pose/volume differs",
        )
        require(
            near(observation["volume_mm3"], before["volume_mm3"])
            and near(observation["center_of_mass_mm"], before["center_of_mass_mm"])
            and near(body["bounding_box_mm"], before["bodies"][0]["bounding_box_mm"]),
            "fresh area inspection changed saved pose/volume",
        )
        dimensions = [
            body["bounding_box_mm"][1][i] - body["bounding_box_mm"][0][i]
            for i in range(3)
        ]
        analytic_area = 2 * (
            dimensions[0] * dimensions[1]
            + dimensions[0] * dimensions[2]
            + dimensions[1] * dimensions[2]
        )
        require(
            near(dimensions, [40, 20, 10]) and near(actual["area_mm2"], analytic_area),
            "actual high-accuracy area does not match preserved cuboid dimensions",
        )
        require(
            near(actual["area_mm2"], prior["native_area_mm2"])
            and prior["pose_parameter_area_match"] is True
            and prior["input_preserved"] is True,
            "root independent numeric facts differ",
        )
        rows.append(
            {
                "file": entry["native_archive_file"],
                "sha256": entry["sha256"],
                "driver_internal": value,
                "driver_expression": expression,
                "native_area_accuracy": actual["native_area_accuracy"],
                "native_area_mm2": actual["area_mm2"],
                "analytic_area_mm2": analytic_area,
                "volume_mm3": observation["volume_mm3"],
                "center_mm": observation["center_of_mass_mm"],
                "bounds_mm": body["bounding_box_mm"],
                "faces": body["faces"],
                "edges": body["edges"],
                "vertices": body["vertices"],
                "exact_input_preserved": True,
                "fresh_area_pose_value_verified": True,
            }
        )
    used = {
        Path(module.__file__).resolve().relative_to(root).as_posix()
        for module in list(sys.modules.values())
        if getattr(module, "__file__", None)
        and Path(module.__file__).resolve().is_relative_to(root / "re/automation")
    }
    used.update(
        name
        for name in native_sources
        if name.startswith("re/automation/CaptureTools/Catalogue/")
        and name.endswith(".json")
    )
    shared_sources = {name: native_sources[name] for name in sorted(used)}
    tools = {path.name: digest(path) for path in Path(__file__).parent.glob("*.py")}
    facts = {
        "schema": 1,
        "task_id": "CadCampaignFusionActTail",
        "status": "five exact native exports admitted for bounded ACT correlation with independent high-accuracy area/pose; tail grammar unqualified",
        "native_research_files_admitted": 5,
        "completed_features": 0,
        "raw_capture_status": capture["status"],
        "raw_area_inspection_status": area["status"],
        "raw_area_inspection_failure": "missing top-level pins.control; unchanged raw failure retained",
        "original_initial_assessment": initial_failure,
        "capture_report_sha256": sha256(raw_capture).hexdigest(),
        "area_report_sha256": sha256(raw_area).hexdigest(),
        "root_revalidation_sha256": scope["evidence"]["root_revalidation"]["sha256"],
        "root_driver_sha256": scope["evidence"]["root_driver"]["sha256"],
        "remote_preservation": remote,
        "source_revision": capture["source_revision"],
        "capture_process": capture["process"],
        "independent_area_process": area["process"],
        "fresh_independent_process_verified": True,
        "capture_script_sha256": capture["script_sha256"],
        "area_executed_wrapper_sha256": area["script_sha256"],
        "area_authored_script_sha256": scope["area_authored_script_sha256"],
        "canonical_control_verifier_sha256": digest(verifier),
        "control_pin": control,
        "control_revalidation": {
            "original_capture_canonical_controls_passed": True,
            "area_deep_copy_envelope_canonical_controls_passed": True,
            "only_added_field": "pins.control = exact original predeclared capture control",
            "raw_measurements_and_failure_unchanged": True,
        },
        "cases": rows,
        "act_tail_semantics_qualified": False,
        "strict_move_edit_qualified": False,
        "raw_CAD_published": False,
        "native_calls_by_child": 0,
    }
    payload = encoded(facts)
    for pattern in [
        rb"/Users/",
        rb"C:\\Users\\",
        rb"entityToken",
        rb"entity_token",
        rb"(?i)authorization:\s*bearer",
        rb"-----BEGIN [A-Z ]*PRIVATE KEY",
    ]:
        require(
            re.search(pattern, payload) is None,
            "sanitized facts contain a forbidden privacy pattern",
        )
    require(not payload.startswith(b"PK\x03\x04"), "raw CAD/container payload detected")
    for name, path in paths.items():
        require(
            digest(path) == scope["evidence"][name]["sha256"],
            "native proof changed during admission",
        )
    for name, value in export_pins.items():
        require(
            digest(args.capture_directory / name) == value,
            "native export changed during admission",
        )
    require(
        all(digest(root / name) == value for name, value in shared_sources.items()),
        "canonical verifier/import dependency changed",
    )
    require(
        scope_path.read_bytes() == scope_raw
        and tools
        == {path.name: digest(path) for path in Path(__file__).parent.glob("*.py")},
        "admission scope/tool changed",
    )
    require(
        paths["area_report"].read_bytes() == raw_area
        and paths["capture_report"].read_bytes() == raw_capture,
        "raw native reports changed",
    )
    pins = {
        "schema": 1,
        "tools": tools,
        "canonical_verifier_sources": shared_sources,
        "manifest_sha256": sha256(scope_raw).hexdigest(),
        "external_evidence": {
            name: entry["sha256"] for name, entry in scope["evidence"].items()
        },
        "exports": export_pins,
    }
    if args.pins:
        require(
            pins == json.loads(args.pins.read_bytes()),
            "accepted admission source/data pins differ",
        )
    output.mkdir()
    (output / "AdmissionFacts.json").write_bytes(payload)
    (output / "SourcePins.json").write_bytes(encoded(pins))
    privacy = {
        "schema": 1,
        "scanned_artifact": "AdmissionFacts.json",
        "facts_sha256": sha256(payload).hexdigest(),
        "patterns": "user-home paths, native entity tokens, authorization/private-key material and raw ZIP/CAD magic",
        "passed": True,
        "raw_reports_or_CAD_copied": False,
    }
    (output / "PrivacyScan.json").write_bytes(encoded(privacy))
    receipt = {
        "facts_sha256": sha256(payload).hexdigest(),
        "source_pins_sha256": sha256(encoded(pins)).hexdigest(),
        "privacy_passed": True,
        "native_research_files_admitted": 5,
        "raw_failures_preserved": True,
        "tail_grammar_qualified": False,
        "strict_move_edit_qualified": False,
        "completed_features": 0,
    }
    (output / "Receipt.json").write_bytes(encoded(receipt))
    print(json.dumps(receipt))


if __name__ == "__main__":
    main()
