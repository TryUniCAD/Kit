import argparse
from hashlib import sha256
import json
from math import isclose, isfinite, pi, sqrt
from pathlib import Path
import re
import subprocess
import sys


def encoded(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()


def require(condition, message):
    if not condition:
        raise ValueError(message)


def numeric(value):
    require(type(value) in (int, float) and isfinite(value), "non-finite semantic quantity")
    return value


def vector(value):
    members = {item.FieldName: item.Value for item in value.Fields}
    return [numeric(members[key]) for key in ("x", "y", "z")]


def unit_vector(value):
    norm = sqrt(sum(item * item for item in value))
    require(norm > 0, "semantic axis has zero length")
    return [item / norm for item in value]


def definition(graph, recipe):
    classes = {"move-body": "DcMoveFeature", "offset-face": "DcOffsetFacesFeature", "pattern-linear": "DcRectangularPattern", "pattern-circular": "DcCircularPattern", "mirror-body": "DcMirrorPattern"}
    feature = graph.OneClass(classes[recipe])
    require(feature.Fields["featureUserName"] == "RecipeFeature", "ambiguous operation feature")
    require(feature.Fields["isSuppressed"] is False and feature.Fields["isZombieFeature"] is False and feature.Fields["bDisabled"] is False, "inactive operation feature")
    sources = []
    parameters = []

    def resolve(owner, field, kind=None):
        node = graph.Resolve(owner.Fields[field], owner.SegmentId)
        require(kind is None or node.ClassName == kind, "semantic reference class differs: " + field)
        sources.append({"owner": owner.ObjectId, "field": field, "target": node.ObjectId, "class": node.ClassName})
        return node

    def binding(owner, field):
        node = resolve(owner, field)
        require(node.ClassName in ("DcDoubleParameter", "DcIntParameter"), "unsupported driving binding class")
        model = resolve(node, "parameter", "Parameter")
        require(resolve(node, "rrOwnerFeature").ObjectId == feature.ObjectId, "operation parameter belongs to another feature")
        require(resolve(model, "dcParameter").ObjectId == node.ObjectId, "model parameter backlink differs")
        value = numeric(node.Fields["value"])
        require(isclose(value, numeric(model.Fields["value"]), abs_tol=1e-12, rel_tol=1e-12), "binding and model quantity disagree")
        require(model.Fields["isDriven"] is False and model.Fields["isOrphan"] is False, "operation model parameter is not live driving state")
        dependencies = []
        users = [item for item in graph.ByClass("Parameter") if item.Fields["isUserDefined"] is True and item.Fields["userName"] == model.Fields["expression"]]
        require(len(users) <= 1, "ambiguous named driving expression")
        if users:
            user = users[0]
            require(isclose(numeric(user.Fields["value"]), value, abs_tol=1e-12, rel_tol=1e-12), "named driving value differs")
            dependencies = [{"id": user.ObjectId, "name": user.Fields["userName"], "expression": user.Fields["expression"], "value_internal": user.Fields["value"], "unit": user.Fields["unit"]}]
        else:
            literal = re.fullmatch(r"\s*([+-]?(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][+-]?\d+)?)\s*(mm|cm|m|in|deg|rad)?\s*", model.Fields["expression"])
            require(literal is not None, "unsupported nonliteral driving expression")
            scales = {None: 1, "mm": 0.1, "cm": 1, "m": 100, "in": 2.54, "deg": pi / 180, "rad": 1}
            require(isclose(float(literal[1]) * scales[literal[2]], value, abs_tol=1e-12, rel_tol=1e-12), "literal driving expression and internal quantity differ")
        result = {"name": model.Fields["userName"], "expression": model.Fields["expression"], "value_internal": value, "unit": model.Fields["unit"], "dependencies": [item["name"] for item in dependencies]}
        parameters.append({"semantic_field": field, "binding_id": node.ObjectId, "model_parameter_id": model.ObjectId, "owner_feature_id": feature.ObjectId, "binding_class": node.ClassName, "quantity": result, "live_dependencies": dependencies})
        return result

    def selected_reference(node):
        require(node.ClassName == "ModelDataRef" and len(node.Fields["dataRefs"].Items) == 1, "selection requires one local reference")
        selected = graph.Resolve(node.Fields["dataRefs"].Items[0])
        sources.append({"owner": node.ObjectId, "field": "dataRefs[0]", "target": selected.ObjectId, "class": selected.ClassName})
        return selected

    def entity_selection(node):
        selected = selected_reference(node)
        recipe_node = resolve(selected, "rRecipe", "EntityRecipe")
        entity = graph.ResolveId(recipe_node.Fields["m_entityId"])
        sources.append({"owner": recipe_node.ObjectId, "field": "m_entityId", "target": entity.ObjectId, "class": entity.ClassName})
        return entity

    def body_selection(node):
        selected = selected_reference(node)
        require(selected.ClassName == "DRBody" and len(selected.Fields["refBodies"].Items) == 1, "operation does not select exactly one body")
        body = graph.Resolve(selected.Fields["refBodies"].Items[0])
        require(body.ClassName == "DcBody", "selected body has no design identity")
        source_body = resolve(body, "rBody", "Body")
        return [{"type": "BRepBody", "name": source_body.Fields["userName"]}]

    def axis(owner, field):
        node = resolve(owner, field, "DRVector")
        members = {item.FieldName: item.Value for item in node.Fields["line3d"].Fields}
        return unit_vector(vector(members["parametricDirection"]))

    result = {"parameters": {}}
    unresolved = ["complete source field ownership and legal variant domain", "final JournalModel and snapshot topology projection", "same-family held-out qualification", "native acceptance of a generated conversion"]
    if recipe == "move-body":
        matrix = resolve(feature, "dcMoveMatrix", "DcMoveMatrix")
        require(resolve(matrix, "rFeature").ObjectId == feature.ObjectId, "move matrix feature backlink differs")
        require(matrix.Fields["moveMethodType"] == 0 and matrix.Fields["moveDirectionType"] == 1, "unsupported move definition or coordinate space")
        x, y, z = (binding(matrix, name) for name in ("translateX", "translateY", "translateZ"))
        entries = list(matrix.Fields["moveTransform"].Entries)
        expected = [1, 0, 0, x["value_internal"], 0, 1, 0, y["value_internal"], 0, 0, 1, z["value_internal"], 0, 0, 0, 1]
        require(len(entries) == 16 and all(isclose(numeric(a), b, abs_tol=1e-12, rel_tol=1e-12) for a, b in zip(entries, expected)), "move transform disagrees with live translation quantities")
        selected = feature.Fields["targetDataRefs"].Items
        require(len(selected) == 1, "move body selection count differs")
        result.update(type="MoveFeature", parametric=True, definition_type="MoveFeatureTranslateXYZDefinition", design_space=True, parameters={"dx_mm": x}, y_distance=y, z_distance=z, input_entities=body_selection(graph.Resolve(selected[0])))
        semantics = {"operation": "translate_body", "translation_mm": [value["value_internal"] * 10 for value in (x, y, z)], "coordinate_space": "design", "transform_row_major_internal_cm": entries}
    elif recipe == "offset-face":
        result.update(type="OffsetFacesFeature", parametric=True, parameters={"distance_mm": binding(feature, "rParamDistance")})
        semantics = {"operation": "offset_faces", "distance_mm": result["parameters"]["distance_mm"]["value_internal"] * 10}
        unresolved.append("selected ASMRecipe face-to-history-topology mapping; input face is not invented from final cache")
    else:
        data = resolve(feature, "rPatternBaseData")
        require(resolve(data, "rDcFeature").ObjectId == feature.ObjectId, "pattern data backlink differs")
        count = binding(data, "rCountUParam")
        require(float(count["value_internal"]).is_integer() and count["value_internal"] >= 1, "invalid pattern count")
        result.update(parametric=True, compute_option=data.Fields["computeOption"], suppressed_ids=list(data.Fields["suppressedOccIds"].Items))
        occurrences = list(data.Fields["patternOccurrences"].Items)
        require(len(occurrences) == count["value_internal"], "pattern occurrence count differs from driving count")
        tags = []
        for ref in occurrences:
            occurrence = graph.Resolve(ref)
            require(occurrence.ClassName == "DcPatternBodyOccurrence" and resolve(occurrence, "rPatternData").ObjectId == data.ObjectId, "pattern occurrence backlink differs")
            tags.append(occurrence.Fields["occTagId"])
        require(len(set(tags)) == len(tags), "duplicate pattern occurrence identity")
        semantics = {"instance_count": count["value_internal"], "occurrence_tags": tags, "suppressed_occurrence_tags": result["suppressed_ids"]}
        source_ref = resolve(data, "rSourceRef", "ModelDataRef")
        if recipe == "mirror-body":
            require(data.ClassName == "DcMirrorPatternData", "mirror data class differs")
            plane = entity_selection(resolve(data, "rRefPlaneDataRef", "ModelDataRef"))
            require(plane.ClassName == "WorkPlane", "mirror plane is not a native work plane")
            values = {item.FieldName: item.Value for item in plane.Fields["plane"].Fields}
            u, v = vector(values["uAxis"]), vector(values["vAxis"])
            normal = unit_vector([u[1]*v[2]-u[2]*v[1], u[2]*v[0]-u[0]*v[2], u[0]*v[1]-u[1]*v[0]])
            if values["normalReversed"]:
                normal = [-value for value in normal]
            result.pop("compute_option")
            result.pop("suppressed_ids")
            users = [item for item in graph.ByClass("Parameter") if item.Fields["userName"] == "seed_width_mm"]
            require(len(users) == 1, "mirror seed driving width is ambiguous")
            width = users[0]
            require(width.Fields["isDriven"] is False and width.Fields["isOrphan"] is False, "mirror seed width is not a live driving dimension")
            seed_binding = resolve(width, "dcParameter", "DcDoubleParameter")
            require(isclose(numeric(seed_binding.Fields["value"]), numeric(width.Fields["value"]), abs_tol=1e-12, rel_tol=1e-12), "seed dimension binding differs")
            result["parameters"]["seed_width_mm"] = {"name": width.Fields["userName"], "expression": width.Fields["expression"], "value_internal": numeric(width.Fields["value"]), "unit": width.Fields["unit"], "dependencies": []}
            sources.append({"field": "seed_width_mm", "target": width.ObjectId, "class": width.ClassName, "role": "seed driving model dimension; not a mirror-owned binding"})
            result.update(type="MirrorFeature", combine=data.Fields["Combine"], plane_origin_mm=[value*10 for value in vector(values["origin"])], plane_normal=normal, input_entities=body_selection(source_ref))
            semantics.update(operation="mirror_bodies", combine=result["combine"], plane_origin_mm=result["plane_origin_mm"], plane_normal=normal)
        else:
            seed = entity_selection(source_ref)
            names = {"DcExtrudeFeature": "ExtrudeFeature", "DcHoleFeature": "HoleFeature"}
            require(seed.ClassName in names, "unsupported selected pattern seed")
            result.update(parameters={"count": count}, input_entities=[{"type": names[seed.ClassName], "name": seed.Fields["featureUserName"]}])
            semantics["source_feature"] = {"id": seed.ObjectId, "native_class": seed.ClassName, "name": seed.Fields["featureUserName"]}
            if recipe == "pattern-linear":
                require(data.ClassName == "DcRectangularPatternData" and data.Fields["extengType"] is False, "unsupported rectangular pattern distance mode")
                spacing = binding(data, "dirU")
                quantity_two = binding(data, "rCountVParam")
                result.update(type="RectangularPatternFeature", direction=axis(data, "rUDirMR"), spacing=spacing, quantity_two=quantity_two, distance_type=1, symmetric_one=data.Fields["isMidU"], symmetric_two=data.Fields["isMidV"])
                semantics.update(operation="rectangular_pattern", direction=result["direction"], spacing_mm=spacing["value_internal"]*10, secondary_count=quantity_two["value_internal"], symmetric_one=result["symmetric_one"], symmetric_two=result["symmetric_two"])
            else:
                require(data.ClassName == "DcCircularPatternData", "circular data class differs")
                angle = binding(data, "rAngle")
                result.update(type="CircularPatternFeature", axis_direction=axis(data, "rAxisDir"), total_angle=angle, symmetric=data.Fields["isMid"])
                semantics.update(operation="circular_pattern", total_angle_radians=angle["value_internal"], axis_direction=result["axis_direction"], symmetric=result["symmetric"])
    return {"feature_id": feature.ObjectId, "native_class": feature.ClassName, "definition": result, "semantics": semantics, "parameter_bindings": parameters, "reference_provenance": sources, "unresolved": unresolved}


def compare(actual, expected, path=""):
    checks = []
    if isinstance(actual, dict):
        for key, item in actual.items():
            require(key in expected, "native observation lacks decoded field: " + path + key)
            checks.extend(compare(item, expected[key], path + key + "/"))
        return checks
    if isinstance(actual, list):
        require(isinstance(expected, list) and len(actual) == len(expected), "native semantic list differs: " + path)
        for i, (a, b) in enumerate(zip(actual, expected, strict=True)):
            checks.extend(compare(a, b, path + str(i) + "/"))
        return checks
    equal = isclose(actual, expected, abs_tol=1e-9, rel_tol=1e-10) if type(actual) in (int, float) and type(expected) in (int, float) else type(actual) is type(expected) and actual == expected
    require(equal, "decoded native semantic value differs: " + path)
    return [{"field": path.removesuffix("/"), "decoded": actual, "native": expected}]


def main():
    parser = argparse.ArgumentParser(description="Decode current operation semantics from saved typed records and compare independent native observations")
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[3])
    parser.add_argument("--reader-root", type=Path)
    parser.add_argument("--ground-truth", type=Path, default=Path(__file__).with_name("GroundTruth.json"))
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    root, output = args.root.resolve(), args.output.resolve()
    reader_root = args.reader_root.resolve() if args.reader_root else root
    require(not output.exists() and not output.is_relative_to(root), "choose unused external output")
    raw_truth = args.ground_truth.read_bytes()
    require(len(raw_truth) <= 1024*1024, "native semantic manifest is oversized")
    truth = json.loads(raw_truth)
    require(truth["schema"] == 1 and len(truth["cases"]) == 10, "expected bounded five-operation ten-file manifest")
    revision = subprocess.check_output(["git", "-C", str(root), "rev-parse", "HEAD"], text=True).strip()
    sources = {path.relative_to(reader_root).as_posix(): sha256(path.read_bytes()).hexdigest() for path in (reader_root / "src").rglob("*") if path.is_file() and path.suffix in (".py", ".json", ".xz")}
    sys.path.insert(0, str(reader_root / "src"))
    from convert.Formats.Fusion.DocumentCodec.ReadDocument import ReadDocument
    from convert.adapters.Fusion.Native.Graph.BuildGraph import BuildGraph
    results = []
    for case in truth["cases"]:
        path = root / case["path"]
        require(not path.is_symlink() and path.resolve().is_relative_to(root / "re/CadCampaign20261204/FusionNative/Inputs"), "unexpected native semantic input")
        raw = path.read_bytes()
        require(len(raw) < 64*1024*1024 and sha256(raw).hexdigest() == case["sha256"], "native semantic input hash differs")
        first = definition(BuildGraph(ReadDocument(raw)), case["recipe"])
        second = definition(BuildGraph(ReadDocument(raw)), case["recipe"])
        require(encoded(first) == encoded(second), "semantic repeat decode differs")
        checks = compare(first["definition"], case["definition"])
        results.append({"path": case["path"], "sha256": case["sha256"], "recipe": case["recipe"], "native_report": case["native_report"], "repeat_decode_identical": True, "confidence": "partial; independent field agreement without same-family heldouts or complete conversion", **first, "native_definition_fields_unprojected": sorted(set(case["definition"]) - set(first["definition"])), "native_comparisons": checks})
    require(revision == subprocess.check_output(["git", "-C", str(root), "rev-parse", "HEAD"], text=True).strip(), "source revision changed during semantic decode")
    used = {Path(module.__file__).resolve().relative_to(reader_root).as_posix() for module in list(sys.modules.values()) if getattr(module, "__file__", None) and Path(module.__file__).resolve().is_relative_to(reader_root / "src")}
    used.update(name for name in sources if name.endswith((".json", ".xz")) and name.startswith("src/convert/Formats/Fusion/"))
    source_pins = {name: sources[name] for name in sorted(used)}
    require(all((reader_root / name).is_file() and sha256((reader_root / name).read_bytes()).hexdigest() == value for name, value in source_pins.items()), "reader source changed during semantic decode")
    report = {"schema": 1, "status": "decoded_fields_verified; complete_feature_semantics_unqualified", "source_revision": revision, "tool_sha256": sha256(Path(__file__).read_bytes()).hexdigest(), "ground_truth_sha256": sha256(raw_truth).hexdigest(), "source_pins": source_pins, "native_reports": truth["native_reports"], "cases": results, "totals": {"files": len(results), "operation_scopes": 5, "native_field_comparisons": sum(len(item["native_comparisons"]) for item in results), "all_repeat_decodes_identical": True, "completed_features": 0, "native_calls": 0}}
    output.mkdir()
    for item in results:
        (output / (Path(item["path"]).stem + ".Semantics.json")).write_bytes(encoded(item))
    payload = encoded(report)
    (output / "SemanticReport.json").write_bytes(payload)
    (output / "Receipt.json").write_bytes(encoded({"report_sha256": sha256(payload).hexdigest(), "source_revision": revision, "tool_sha256": report["tool_sha256"], "ground_truth_sha256": report["ground_truth_sha256"], "strict_decode_qualified": False}))
    print(json.dumps({"report_sha256": sha256(payload).hexdigest(), **report["totals"]}))


if __name__ == "__main__":
    main()
