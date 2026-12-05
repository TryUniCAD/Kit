import hashlib
import json
from math import isfinite
import os
from pathlib import Path
import re
import runpy
import sys
import time

PINS = {
    "re/automation/PairedCaptures/FusionCapture.py": "afb47d9939aad5892c770ba127e50633cc78349a815849121a8ae66533a3771e",
    "re/automation/PairedCaptures/FusionBindings.py": "bac7b4426fba087cce738e816871b9419c4adecad6c88c9470d9a6d4b0f3e3d9",
    "re/automation/PairedCaptures/FusionFreshProcess.py": "4238a34afd4812a708281fd6865d62d24bc0a3a357595aeeee1eda3feaedcc87",
    "re/automation/CaptureTools/Catalogue/Fusion/VerifyReport.py": "39965c05a906f111fcceb8b32d281a146827ebf6195077e938faa057b78886be",
}
INPUTS = {
    "HoleBaseline.f3d": "d091f4ef8ba41ab4627997944644107745c3f41f74dddb1e369a4b45983e9b34",
    "HoleSimpleEditDiameterMm.f3d": "1f97a8c87bca91bd48a3c03958d70567fbe0dc815fcb1f8f91dfe43844318a53",
    "HoleSimpleEditHoleDepthMm.f3d": "a71ce30083400210cb7530fc92c8e54a25cb877008a1e9bf45c93a8182487b68",
}


def require(value, message):
    if not value:
        raise ValueError(message)


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def safe_error(error, stage):
    text = str(error).encode("utf-8", errors="replace")
    return {
        "stage": stage,
        "type": type(error).__name__,
        "message_sha256": hashlib.sha256(text).hexdigest(),
        "message_bytes": len(text),
    }


def object_type(value):
    text = value.objectType
    require(
        isinstance(text, str)
        and re.fullmatch(
            r"adsk::[A-Za-z][A-Za-z0-9]*(?:::[A-Za-z][A-Za-z0-9]*)+", text
        ),
        "unqualified API object type",
    )
    return text


def vector(value):
    result = [value.x, value.y, value.z]
    require(
        all(type(item) in (float, int) and isfinite(item) for item in result),
        "nonfinite native vector",
    )
    return result


def parameter(value):
    require(value is not None, "missing native model parameter")
    require(
        isfinite(value.value) and isinstance(value.unit, str) and len(value.unit) <= 16,
        "unqualified parameter value or unit",
    )
    require(
        isinstance(value.name, str)
        and len(value.name) <= 64
        and isinstance(value.expression, str)
        and len(value.expression) <= 128,
        "unqualified parameter text",
    )
    return {
        "object_type": object_type(value),
        "name": value.name,
        "unit": value.unit,
        "expression": value.expression,
        "value_internal": value.value,
    }


def control_sample(reading):
    return {
        "body_count": reading["body_count"],
        "bodies": [{"solid": value["solid"]} for value in reading["bodies"]],
        "volume_mm3": reading["volume_mm3"],
        "center_of_mass_mm": reading["center_of_mass_mm"],
        "feature_tree": [
            {
                "health": {
                    "raw": value["health"]["raw"],
                    "state": value["health"]["state"],
                },
                "suppressed": value["suppressed"],
                "rolled_back": value["rolled_back"],
            }
            for value in reading["feature_tree"]
        ],
    }


def point_definition(adsk, hole):
    raw = hole.holePositionDefinition
    require(raw is not None, "parametric hole position definition is absent")
    kind = object_type(raw)
    definition = adsk.fusion.PointHolePositionDefinition.cast(raw)
    require(
        definition is not None,
        "position definition is outside PointHolePositionDefinition",
    )
    raw_point = definition.point
    require(raw_point is not None, "position definition point is absent")
    point_kind = object_type(raw_point)
    point = adsk.core.Point3D.cast(raw_point)
    vertex = adsk.fusion.BRepVertex.cast(raw_point)
    require(
        (point is not None) != (vertex is not None),
        "position point is neither exactly Point3D nor BRepVertex",
    )
    coordinates = point if point is not None else vertex.geometry
    raw_support = definition.planarEntity
    require(raw_support is not None, "position definition planar entity is absent")
    support_kind = object_type(raw_support)
    support = adsk.fusion.BRepFace.cast(raw_support)
    require(support is not None, "position support is outside BRepFace")
    plane = adsk.core.Plane.cast(support.geometry)
    require(plane is not None, "position support is not planar")
    success, normal = support.evaluator.getNormalAtPoint(support.pointOnFace)
    require(success is True, "support evaluator did not return a normal")
    return {
        "position_definition_object_type": kind,
        "point_object_type": point_kind,
        "point_is_point3d": point is not None,
        "point_is_brep_vertex": vertex is not None,
        "definition_point_internal_cm": vector(coordinates),
        "planar_entity_object_type": support_kind,
        "support_plane_origin_internal_cm": vector(plane.origin),
        "support_plane_parametric_normal": vector(plane.normal),
        "support_face_outward_normal": vector(normal),
        "support_face_is_param_reversed": support.isParamReversed,
        "support_face_edge_count": support.edges.count,
    }, support


def observe_hole(adsk, fresh, design, result):
    root = design.rootComponent
    require(
        root.features.holeFeatures.count == 1
        and root.features.extrudeFeatures.count == 1,
        "unexpected feature inventory",
    )
    hole = root.features.holeFeatures.item(0)
    seed = root.features.extrudeFeatures.item(0)
    timeline = design.timeline
    original = timeline.markerPosition
    before = hole.timelineObject.index
    require(
        original == timeline.count and before == 2 and timeline.count == 3,
        "owned input is not the measured complete three-feature history",
    )
    snapshot, _ = point_definition(adsk, hole)
    require(
        hole.isParametric is True
        and hole.assemblyContext is None
        and hole.nativeObject is None
        and hole.parentComponent == root,
        "hole context is not the local parametric root",
    )
    extent = adsk.fusion.DistanceExtentDefinition.cast(hole.extentDefinition)
    require(extent is not None, "hole extent is outside DistanceExtentDefinition")
    result.update(
        {
            "original_timeline_marker": original,
            "hole_timeline_index": before,
            "at_end": {
                "position_definition": snapshot,
                "hole_position_internal_cm": vector(hole.position),
                "hole_direction": vector(hole.direction),
                "is_default_direction": hole.isDefaultDirection,
                "hole_type": int(hole.holeType),
                "hole_tap_type": int(hole.holeTapType),
                "is_parametric": hole.isParametric,
                "is_suppressed": hole.isSuppressed,
                "health_state": int(hole.healthState),
                "extent_object_type": object_type(hole.extentDefinition),
                "diameter": parameter(hole.holeDiameter),
                "depth": parameter(extent.distance),
                "tip_angle": parameter(hole.tipAngle),
            },
        }
    )
    require(
        result["at_end"]["health_state"] == 0
        and result["at_end"]["is_suppressed"] is False,
        "hole feature is not healthy",
    )
    try:
        require(
            hole.timelineObject.rollTo(True) is True
            and timeline.markerPosition == before,
            "timeline did not reach immediately before the hole",
        )
        current, face = point_definition(adsk, hole)
        participants = list(hole.participantBodies)
        require(
            len(participants) == 1 and seed.bodies.count == 1,
            "before-feature body roster is not singular",
        )
        end_matches = sum(
            fresh["same_entity"](design, face, seed.endFaces.item(i))
            for i in range(seed.endFaces.count)
        )
        start_matches = sum(
            fresh["same_entity"](design, face, seed.startFaces.item(i))
            for i in range(seed.startFaces.count)
        )
        same_participant = fresh["same_entity"](design, face.body, participants[0])
        same_seed = fresh["same_entity"](design, face.body, seed.bodies.item(0))
        edges = []
        for i in range(face.edges.count):
            edge = face.edges.item(i)
            line = adsk.core.Line3D.cast(edge.geometry)
            require(
                line is not None
                and edge.startVertex is not None
                and edge.endVertex is not None,
                "selected predecessor face has a nonline or missing endpoint",
            )
            edges.append(
                {
                    "object_type": object_type(edge.geometry),
                    "start_internal_cm": vector(edge.startVertex.geometry),
                    "end_internal_cm": vector(edge.endVertex.geometry),
                }
            )
        result["before_hole"] = {
            "timeline_marker": timeline.markerPosition,
            "position_definition": current,
            "participant_count": len(participants),
            "support_body_matches_participant": same_participant,
            "support_body_matches_seed": same_seed,
            "support_face_matches_seed_end_count": end_matches,
            "support_face_matches_seed_start_count": start_matches,
            "source_face_edge_endpoints": edges,
        }
        require(
            same_participant and same_seed and end_matches == 1 and start_matches == 0,
            "selected support does not belong to the exact predecessor end face",
        )
    finally:
        if timeline.markerPosition != original:
            timeline.markerPosition = original
        require(
            timeline.markerPosition == original,
            "owned timeline marker was not restored",
        )
        result["timeline_marker_restored"] = timeline.markerPosition
    again, _ = point_definition(adsk, hole)
    require(again == snapshot, "position definition changed during getter inspection")
    require(
        vector(hole.position) == result["at_end"]["hole_position_internal_cm"]
        and vector(hole.direction) == result["at_end"]["hole_direction"]
        and hole.isDefaultDirection == result["at_end"]["is_default_direction"],
        "hole pose changed after marker restoration",
    )
    return result


def run_capture(application, output_directory, source_root, input_directory, process):
    root = Path(source_root).resolve()
    output = Path(output_directory).resolve()
    inputs = Path(input_directory).resolve()
    require(
        process["pid"] == os.getpid()
        and type(process["start_unix_seconds"]) in (int, float)
        and process["start_unix_seconds"] > 0,
        "parent must bind the exact owned PID and creation time",
    )
    require(
        application.documents.count == 0,
        "getter probe requires the root-owned empty Fusion session",
    )
    require(
        not output.exists()
        and not output.is_relative_to(root)
        and not output.is_relative_to(inputs),
        "choose unused external native output",
    )
    paths = {name: inputs / name for name in INPUTS}
    require(
        all(
            not path.is_symlink() and path.is_file() and digest(path) == INPUTS[name]
            for name, path in paths.items()
        ),
        "immutable three-input Hole roster differs",
    )
    initial = {
        path.relative_to(root).as_posix(): digest(path)
        for path in (root / "re/automation").rglob("*")
        if path.is_file() and path.suffix in (".py", ".json")
    }
    require(
        all(initial.get(name) == value for name, value in PINS.items()),
        "native helper source pins differ",
    )
    sys.path.insert(0, str(root / "re/automation"))
    helper = runpy.run_path(str(root / "re/automation/PairedCaptures/FusionCapture.py"))
    bindings = runpy.run_path(
        str(root / "re/automation/PairedCaptures/FusionBindings.py")
    )
    helper["capture_sketch_bindings"] = bindings["capture_sketch_bindings"]
    fresh = runpy.run_path(
        str(root / "re/automation/PairedCaptures/FusionFreshProcess.py")
    )
    verifier = runpy.run_path(
        str(root / "re/automation/CaptureTools/Catalogue/Fusion/VerifyReport.py")
    )["VerifyControls"]
    control = root / helper["CONTROL"]
    require(
        digest(control)
        == "09980af5a2c9e03e0fc9246ed0b20e796c8f5574c8838d255c85bdd08ea1aa9c",
        "healthy control differs",
    )
    pin = {
        "path": helper["CONTROL"],
        "sha256": digest(control),
        "size_bytes": control.stat().st_size,
    }
    script_hash = digest(Path(__file__))
    report = {
        "schema": 1,
        "task_id": "CadCampaignFusionHoleIntentProposal",
        "helper_source_revision": "57e6d88bf245d9a201e895fd7aea25e36fca307a",
        "application_build": application.version,
        "process": {
            "pid": process["pid"],
            "start_unix_seconds": process["start_unix_seconds"],
        },
        "script_sha256": script_hash,
        "pins": {"control": pin, **PINS},
        "inputs": INPUTS,
        "stages": [],
        "errors": [],
        "status": "started",
        "native_model_setters": 0,
        "save_calls": 0,
        "export_calls": 0,
        "timeline_policy": "navigation only; all owned markers must be restored",
        "strict_decode_qualified": False,
        "completed_features": 0,
        "started_unix_seconds": time.time(),
    }
    owned = []
    output.mkdir()

    def control_reading(label):
        private = {}
        fresh["measure_control"](helper, application, pin, owned, private, label)
        reading = private[label]
        report[label] = {
            "native_input": reading["native_input"],
            "compute_all_return": reading["compute_all_return"],
            "before_recompute": control_sample(reading["before_recompute"]),
            "after_recompute": control_sample(reading["after_recompute"]),
        }

    try:
        control_reading("healthy_control_before")
        for name, path in paths.items():
            document = helper["reopen"](application, path, owned)
            try:
                design = helper["design_of"](document)
                stage = {
                    "file": name,
                    "sha256": INPUTS[name],
                    "observed": {},
                    "status": "started",
                }
                report["stages"].append(stage)
                observe_hole(helper["adsk"], fresh, design, stage["observed"])
                stage["status"] = "complete"
            finally:
                helper["close"](document, owned)
    except Exception as error:
        report["errors"].append(safe_error(error, "getter_inspection"))
    finally:
        for document in list(owned):
            try:
                helper["close"](document, owned)
            except Exception as error:
                report["errors"].append(safe_error(error, "owned_document_cleanup"))
        try:
            control_reading("healthy_control_after")
            verifier(report)
        except Exception as error:
            report["errors"].append(
                safe_error(error, "control_after_and_canonical_verification")
            )
        for document in list(owned):
            try:
                helper["close"](document, owned)
            except Exception as error:
                report["errors"].append(safe_error(error, "control_document_cleanup"))
        try:
            require(
                application.documents.count == 0 and not owned,
                "owned documents remain open",
            )
            require(
                all(digest(path) == INPUTS[name] for name, path in paths.items())
                and digest(control) == pin["sha256"],
                "original input or control changed",
            )
            final_sources = {
                path.relative_to(root).as_posix(): digest(path)
                for path in (root / "re/automation").rglob("*")
                if path.is_file() and path.suffix in (".py", ".json")
            }
            require(
                final_sources == initial and digest(Path(__file__)) == script_hash,
                "native helper roster or getter script changed",
            )
        except Exception as error:
            report["errors"].append(safe_error(error, "final_preservation"))
        report["imported_helper_sources"] = {
            Path(module.__file__)
            .resolve()
            .relative_to(root)
            .as_posix(): initial.get(
                Path(module.__file__).resolve().relative_to(root).as_posix()
            )
            for module in list(sys.modules.values())
            if getattr(module, "__file__", None)
            and Path(module.__file__).resolve().is_relative_to(root / "re/automation")
        }
        if any(value is None for value in report["imported_helper_sources"].values()):
            report["errors"].append(
                safe_error(
                    ValueError("imported helper is absent from sealed source census"),
                    "imported_helper_pin_check",
                )
            )
        report["all_timeline_markers_restored"] = len(report["stages"]) == 3 and all(
            row["observed"].get("timeline_marker_restored")
            == row["observed"].get("original_timeline_marker")
            for row in report["stages"]
        )
        report["ended_unix_seconds"] = time.time()
        report["status"] = (
            "complete"
            if not report["errors"] and len(report["stages"]) == 3
            else "failed"
        )
        payload = (
            json.dumps(report, sort_keys=True, indent=2, allow_nan=False) + "\n"
        ).encode()
        with (output / "HoleGetterReport.json").open("xb") as stream:
            stream.write(payload)
        receipt = {
            "schema": 1,
            "report_sha256": hashlib.sha256(payload).hexdigest(),
            "script_sha256": script_hash,
            "status": report["status"],
            "native_capture_complete": report["status"] == "complete",
            "strict_decode_qualified": False,
            "completed_features": 0,
        }
        with (output / "HoleGetterReceipt.json").open("x") as stream:
            json.dump(receipt, stream, sort_keys=True, indent=2)
            stream.write("\n")
    return report
