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


def inspect(content, native, modules):
    (
        open_document,
        SldprtArchive,
        NativePartModel,
        ReadCutConfig,
        ReadCutLinks,
        ReadCutProof,
        BuildPrism,
        ReadPartMass,
        ReadMassRings,
        IsSameRing,
    ) = modules
    archive = SldprtArchive.from_bytes(content)
    resolved = archive.require("Contents/Config-0-ResolvedFeatures")
    config = ReadCutConfig(archive.require("Contents/Config-0"), 19000)
    links = ReadCutLinks(resolved, config)
    proof = ReadCutProof(links, config)
    require(
        proof.Links.Cursor.Offset == len(resolved),
        "cut history does not close at stream end",
    )
    model = NativePartModel(archive, None)
    document = open_document(
        content,
        source_format="solidworks.sldprt",
        strict=True,
        include_brep=True,
        include_tessellation=False,
    )
    repeated = open_document(
        content,
        source_format="solidworks.sldprt",
        strict=True,
        include_brep=True,
        include_tessellation=False,
    )
    require(
        document.to_json(indent=None) == repeated.to_json(indent=None),
        "full SDK repeat differs",
    )
    checks = []

    def check(field, actual, expected, strict=False):
        agreement = actual == expected if strict else equal(actual, expected)
        checks.append(
            {
                "field": field,
                "actual": actual,
                "native_or_derived_expected": expected,
                "agreement": agreement,
            }
        )

    features = {
        f.attributes.get("native_object_id"): f for f in document.feature_timeline
    }
    sketches = {s.id: s for s in document.sketches}
    planes = {p.id: p for p in document.support_planes}
    operations = {o.object_id: o for o in model.operations}
    boss_id = links.BossValue["native_feature_id"]
    cut_id = proof.Operation["native_feature_id"]
    boss, cut = features[boss_id], features[cut_id]
    require(
        len(model.operations) == 2
        and [o.object_id for o in model.operations] == [boss_id, cut_id],
        "two source-ordered operations required",
    )
    require(
        operations[cut_id].dependencies == (boss_id, links.CutProfile.FeatureId),
        "cut dependencies do not own earlier boss/profile",
    )
    require(
        operations[cut_id].selection_references
        == ((boss_id, proof.Operation["solid_body"]["body_id"]),),
        "cut selected body owner differs",
    )
    owner_results = []
    for feature, end, display, expected_kind in [
        (
            boss,
            links.BossValue["end_specification"],
            links.BossEnd["depth_display"],
            "create",
        ),
        (
            cut,
            proof.Operation["end_specification"],
            proof.Operation["end_specification"]["depth_display"],
            "cut",
        ),
    ]:
        observation = next(
            f for f in native["feature_tree"] if f["name"] == feature.name
        )
        api = observation["operation"]
        definition = feature.definition
        require(definition is not None, "missing public extrusion intent")
        check(feature.name + ":operation", feature.operation.value, expected_kind)
        check(
            feature.name + ":stored_reverse_code",
            bool(end["direction"]),
            api["reverse_direction"],
            True,
        )
        check(
            feature.name + ":end_code", end["conditions"][0], api["end_condition"], True
        )
        check(
            feature.name + ":end_condition",
            definition.end_condition.value,
            {0: "blind", 1: "through_all"}[api["end_condition"]],
            True,
        )
        check(feature.name + ":symmetric", definition.symmetric, False, True)
        owner = None
        if display is not None:
            length = display["dimension"]
            wire = struct.unpack_from("<d", resolved, length["value_offset"])[0]
            check(feature.name + ":owned_D1_wire_m", wire, api["depth_m"], True)
            (parameter,) = [
                p
                for p in document.parameters
                if p.owner_id == feature.id and p.name == length["parameter_name"]
            ]
            check(
                feature.name + ":live_D1_native_value",
                parameter.attributes["native_value"],
                wire,
                True,
            )
            check(
                feature.name + ":live_D1_definition_mm",
                parameter.value.value,
                definition.length.value,
            )
            check(
                feature.name + ":live_D1_length_mm",
                definition.length.value,
                wire * 1000,
            )
            check(
                feature.name + ":live_D1_driving", parameter.role.value, "driving", True
            )
            check(
                feature.name + ":live_D1_ownership",
                parameter.id in feature.parameter_ids,
                True,
                True,
            )
            owner = {
                "native_dimension_id": length["native_dimension_id"],
                "parameter_object": length["parameter_object"],
                "parameter_name": length["parameter_name"],
                "native_value_offset": length["value_offset"],
                "wire_m": wire,
                "public_parameter_id": parameter.id,
                "public_mm": definition.length.value,
            }
        else:
            check(
                feature.name + ":through_all_has_no_length",
                definition.length,
                None,
                True,
            )
            check(
                feature.name + ":through_all_has_no_depth_display",
                api["end_condition"],
                1,
                True,
            )
        sketch = sketches[feature.sketch_id]
        frame = planes[sketch.support_plane_id].transform
        api_sketch = next(s for s in native["sketches"] if s["name"] == sketch.name)
        native_axes = native_frame(api_sketch)
        for axis in ["origin", "x_axis", "y_axis", "z_axis"]:
            check(
                feature.name + ":frame_" + axis,
                coords(getattr(frame, axis)),
                native_axes[axis],
            )
        physical = [
            v * (-1 if definition.reversed else 1) for v in coords(definition.direction)
        ]
        native_physical = [
            v
            * (-1 if api["reverse_direction"] else 1)
            * (-1 if expected_kind == "cut" else 1)
            for v in native_axes["z_axis"]
        ]
        check(feature.name + ":world_physical_direction", physical, native_physical)
        owner_results.append(
            {
                "feature_id": feature.id,
                "feature_name": feature.name,
                "source_operation_id": feature.attributes["native_object_id"],
                "source_profile_id": operations[
                    feature.attributes["native_object_id"]
                ].profile_id,
                "closed_history_expected_operation": expected_kind,
                "public_operation": feature.operation.value,
                "api_reverse_direction": api["reverse_direction"],
                "neutral_reversed": definition.reversed,
                "native_sketch_normal_world": native_axes["z_axis"],
                "neutral_direction_world": coords(definition.direction),
                "physical_direction_world": physical,
                "native_physical_direction_world": native_physical,
                "depth_owner": owner,
            }
        )
    require(
        document.brep is not None
        and len(document.bodies) == 1
        and len(document.brep.bodies) == 1,
        "full SDK requires one complete body",
    )
    require(
        not document.brep.validate(frozenset(b.id for b in document.bodies)),
        "full SDK linked B-rep invalid",
    )
    body = document.bodies[0]
    require(
        document.brep.bodies[0].design_body_id == body.id,
        "full SDK B-rep body link differs",
    )
    bounds = body.topology.bounding_box
    public_bounds = coords(bounds.minimum) + coords(bounds.maximum)
    check("full_sdk:body_count", len(document.bodies), native["body_count"], True)
    check("full_sdk:volume_mm3", body.topology.volume, native["volume_mm3"])
    check(
        "full_sdk:centroid_mm",
        body.attributes["solidworks.body_centroid_mm"],
        native["center_of_mass_mm"],
    )
    api_boss = next(f for f in native["feature_tree"] if f["name"] == boss.name)[
        "operation"
    ]
    api_sketch = next(
        s for s in native["sketches"] if s["name"] == sketches[boss.sketch_id].name
    )
    api_normal = native_frame(api_sketch)["z_axis"]
    api_points = [
        point
        for entity in api_sketch["entities"]
        if entity["type"] == 0 and not entity["construction"]
        for point in (entity["start_world_mm"], entity["end_world_mm"])
    ]
    api_points += [
        [
            point[i]
            + api_boss["depth_m"]
            * 1000
            * api_normal[i]
            * (-1 if api_boss["reverse_direction"] else 1)
            for i in range(3)
        ]
        for point in list(api_points)
    ]
    api_derived_bounds = [min(point[i] for point in api_points) for i in range(3)] + [
        max(point[i] for point in api_points) for i in range(3)
    ]
    check(
        "full_sdk:api_sketch_depth_derived_bounds_mm", public_bounds, api_derived_bounds
    )
    require(body.final_feature_id == cut.id, "final body does not resolve reached cut")

    def prism(feature, lower, upper):
        sketch = sketches[feature.sketch_id]
        frame = planes[sketch.support_plane_id].transform
        require(
            len(sketch.closed_profile_entity_ids) == 1
            and len(sketch.closed_profile_entity_ids[0]) == 4,
            "one closed four-edge profile required",
        )
        entities = {e.id: e for e in sketch.entities}
        parts = tuple(entities[i].geometry for i in sketch.closed_profile_entity_ids[0])
        require(
            all(type(g).__name__ == "LineGeometry" for g in parts),
            "nonlinear cut profile unsupported",
        )
        result, volume, area, box = BuildPrism(body.id, frame, parts, lower, upper)
        mass = ReadPartMass(result, box)
        require(
            mass is not None and equal(mass.Volume, volume),
            "generated prism integration differs",
        )
        return result, mass, box

    boss_depth = boss.definition.length.value
    require(
        not boss.definition.reversed
        and cut.definition.reversed
        and not boss.definition.symmetric
        and not cut.definition.symmetric,
        "bounded cut directions differ",
    )
    cut_depth = (
        min(cut.definition.length.value, boss_depth)
        if cut.definition.length is not None
        else boss_depth
    )
    require(0 < cut_depth <= boss_depth, "cut depth does not intersect stock")
    stock, stock_mass, stock_box = prism(boss, 0, boss_depth)
    tool, tool_mass, tool_box = prism(cut, -cut_depth, 0)
    require(
        all(
            a >= b - 1e-7
            for a, b in zip(coords(tool_box.minimum), coords(stock_box.minimum))
        )
        and all(
            a <= b + 1e-7
            for a, b in zip(coords(tool_box.maximum), coords(stock_box.maximum))
        ),
        "cut tool does not lie within stock extent",
    )
    volume = stock_mass.Volume - tool_mass.Volume
    centroid = [
        (stock_mass.Volume * a - tool_mass.Volume * b) / volume
        for a, b in zip(stock_mass.Centroid, tool_mass.Centroid, strict=True)
    ]
    check("intent_difference:volume_mm3", volume, native["volume_mm3"])
    check("intent_difference:centroid_mm", centroid, native["center_of_mass_mm"])
    check(
        "intent_difference:api_sketch_depth_derived_bounds_mm",
        coords(stock_box.minimum) + coords(stock_box.maximum),
        api_derived_bounds,
    )
    saved = ReadMassRings(document.brep)
    expected = ReadMassRings(stock) + tuple(
        tuple(reversed(ring)) for ring in ReadMassRings(tool)
    )
    matches = [
        [i for i, ring in enumerate(expected) if IsSameRing(actual, ring)]
        for actual in saved
    ]
    rings_match = (
        len(matches) == len(expected)
        and all(len(m) == 1 for m in matches)
        and len({m[0] for m in matches if m}) == len(expected)
    )
    check("intent_difference:all_directed_face_rings", rings_match, True, True)
    return {
        "source_sha256": digest(content),
        "neutral_sha256": digest(document.to_json(indent=None).encode()),
        "repeat_decode_identical": True,
        "retained_native_only_features": sum(
            type(f.definition).__name__ == "NativeFeatureDefinition"
            for f in document.feature_timeline
        ),
        "read_status_metadata": {
            name: document.metadata.get(name)
            for name in [
                "kit.research_read_status",
                "vendor_loadable",
                "application_usable",
            ]
        },
        "checks": checks,
        "features": owner_results,
        "closed_history": {
            "resolved_bytes": len(resolved),
            "cursor_end": links.Cursor.Offset,
            "earlier_boss_id": boss_id,
            "earlier_boss_transfer": links.BossValue["transfer_object"],
            "cut_id": cut_id,
            "cut_parent_transfer": proof.Operation["parent_transfer_object"],
            "cut_transfer": proof.Operation["transfer_object"],
            "cut_target_body_id": proof.Operation["solid_body"]["body_id"],
            "cut_profile_id": links.CutProfile.FeatureId,
            "final_body_feature_id": body.final_feature_id,
            "source_body_selection": list(
                map(list, operations[cut_id].selection_references)
            ),
        },
        "geometry": {
            "method": "full linked SDK B-rep plus independent stock/tool intent prisms, signed mass difference and directed boundary-ring multiset",
            "mass_cache_used": False,
            "direct_native_body_bounds": "not_recorded_in_existing_API_report",
            "api_sketch_depth_derived_stock_bounds_mm": api_derived_bounds,
            "stock_volume_mm3": stock_mass.Volume,
            "cut_tool_volume_mm3": tool_mass.Volume,
            "cut_tool_depth_mm": cut_depth,
            "result_volume_mm3": volume,
            "result_centroid_mm": centroid,
            "expected_directed_rings": len(expected),
            "saved_directed_rings": len(saved),
            "all_directed_rings_match": rings_match,
        },
        "unresolved": "complete source domains, held-out rule qualification, writer and native converted-output acceptance remain open",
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
    require(
        digest(truth_raw) == scope["native_truth_sha256"],
        "native truth differs from input scope",
    )
    require(
        len(truth["cases"]) == 6
        and sum(len(c["archives"]) for c in truth["cases"]) == 66,
        "expected six cut cases and 66 archives",
    )
    accepted = json.loads(args.pins.read_bytes()) if args.pins else None
    if accepted:
        require(
            accepted["tool_sha256"] == tool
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
    from convert import open_document
    from convert.adapters.solidworks.Container.Container import SldprtArchive
    from convert.adapters.solidworks.Core.Adapter import NativePartModel
    from convert.adapters.solidworks.Config.CutConfig import ReadCutConfig
    from convert.adapters.solidworks.Resolved.Cut.CutLinks import ReadCutLinks
    from convert.adapters.solidworks.Resolved.Cut.CutProof import ReadCutProof
    from convert.Geometry.Extrude.Polygon.PolygonExtrude import BuildPrism
    from convert.adapters.solidworks.Core.Partition.PartMass import ReadPartMass
    from convert.adapters.solidworks.Core.Partition.PartMassRings import ReadMassRings
    from convert.adapters.solidworks.Core.TypedResolved.Geometry.CheckSavedPrism import (
        IsSameRing,
    )

    modules = (
        open_document,
        SldprtArchive,
        NativePartModel,
        ReadCutConfig,
        ReadCutLinks,
        ReadCutProof,
        BuildPrism,
        ReadPartMass,
        ReadMassRings,
        IsSameRing,
    )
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
            print("verified " + str(len(results)) + " cut archives", flush=True)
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
    require(len(results) == 66, "cut corpus did not run exhaustively")
    source_pins = {
        "reader_sources": pins,
        "data_pins": data_pins,
        "truth_sha256": digest(truth_raw),
        "input_scope_sha256": digest(scope_raw),
        "tool_sha256": tool,
        "source_custody_sha256": digest((reader / "SourceCustody.json").read_bytes()),
    }
    if accepted:
        require(
            source_pins == accepted,
            "accepted complete source or native input closure differs",
        )
    payload = {
        "schema": 1,
        "status": "research comparison; complete cut semantics and native converted-output acceptance remain unqualified",
        "reader_source_revision": "a7cf9be554b10c9ceb6d42e7b9f44c0308c6671d",
        "source_custody_sha256": digest((reader / "SourceCustody.json").read_bytes()),
        "source_patch_files": json.loads(
            (reader / "SourceCustody.json").read_bytes()
        ).get("patch_files", {}),
        "source_pins": pins,
        "data_pins": data_pins,
        "truth_sha256": digest(truth_raw),
        "input_scope_sha256": digest(scope_raw),
        "tool_sha256": tool,
        "results": results,
        "totals": {
            "files": len(results),
            "cases": len(cases),
            "checks": dict(counts),
            "mismatch_fields": dict(mismatches),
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
                "truth_sha256": digest(truth_raw),
                "native_acceptance": False,
            }
        )
    )
    print(json.dumps({"report_sha256": digest(raw), **payload["totals"]}))


if __name__ == "__main__":
    main()
