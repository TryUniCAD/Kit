import argparse
from collections import Counter
from collections.abc import Mapping
from dataclasses import fields, is_dataclass
from hashlib import sha256
import json
from math import isclose
from pathlib import Path
import subprocess
import sys


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def tree(value):
    if is_dataclass(value):
        return {field.name: tree(getattr(value, field.name)) for field in fields(value)}
    if isinstance(value, bytes):
        return {"bytes": len(value), "sha256": sha256(value).hexdigest()}
    if isinstance(value, Mapping):
        return {key: tree(item) for key, item in value.items()}
    if isinstance(value, (tuple, list)):
        return [tree(item) for item in value]
    return value


def same(actual, expected):
    if type(actual) in (float, int) and type(expected) in (float, int):
        return isclose(actual, expected, rel_tol=1e-9, abs_tol=1e-6)
    if isinstance(actual, (tuple, list)) and isinstance(expected, (tuple, list)):
        return len(actual) == len(expected) and all(same(a, b) for a, b in zip(actual, expected, strict=True))
    return actual == expected


def inspect_seed(graph, truth):
    from convert.adapters.Fusion.Native.Graph.GraphChecks import LinkedNodes, ResolveField
    from convert.adapters.Fusion.Native.Graph.GraphValues import ObjectFields, PointCoords

    seeds = [node for node in graph.ByClass("MSketch") if node.Fields.get("userName") == "SeedProfile"]
    if len(seeds) != 1:
        raise ValueError("SeedProfile must resolve uniquely in this research corpus")
    seed = seeds[0]
    owner = ResolveField(graph, seed, "rDcNode", "DcSketch")
    children = LinkedNodes(graph, seed, "children")
    constraints = LinkedNodes(graph, seed, "constraints")
    dimensions = LinkedNodes(graph, seed, "dimensions")
    lines = [node for node in children if node.ClassName == "Line3D"]
    points = [node for node in children if node.ClassName == "Point3D"]
    circles = [node for node in children if node.ClassName == "CircArc3D"]
    native = truth["seed_sketch"]
    checks = []

    def check(field, actual, expected):
        equal = same(actual, expected)
        checks.append({"field": field, "actual": tree(actual), "expected": tree(expected), "equal": equal})
        if not equal:
            raise ValueError("Independent native seed observation disagrees: " + field)

    check("seed_point_count", len(points), native["point_count"])
    check("seed_curve_count", len(lines) + len(circles), len(native["curves"]))
    check("seed_constraint_count", len(constraints), len(native["constraints"]))
    check("seed_dimension_count", len(dimensions), len(native["dimensions"]))
    line_data = []
    for node in lines:
        start = ResolveField(graph, node, "rStartPoint", "Point3D")
        end = ResolveField(graph, node, "rEndPoint", "Point3D")
        start_mm = [number * 10 for number in PointCoords(start.Fields["point"])]
        end_mm = [number * 10 for number in PointCoords(end.Fields["point"])]
        matches = [curve for curve in native["curves"] if curve["type"] == "SketchLine" and same(curve["start_world_mm"], start_mm) and same(curve["end_world_mm"], end_mm)]
        check(node.Identity + "/native_line_match", len(matches), 1)
        check(node.Identity + "/fixed", node.Fields["isFixed"], matches[0]["fixed"])
        line_data.append({"id": node.Identity, "start_id": start.Identity, "end_id": end.Identity, "start_mm": start_mm, "end_mm": end_mm, "fixed": node.Fields["isFixed"], "fully_constrained": node.Fields["isFullyConstrained"], "plane_normal": tree(node.Fields["planeNormal"]), "fields": tree(node.Fields)})
    point_data = [{"id": node.Identity, "point_mm": [number * 10 for number in PointCoords(node.Fields["point"])], "origin": node.Fields["isOrigin"], "fixed": node.Fields["isFixed"], "fully_constrained": node.Fields["isFullyConstrained"]} for node in points]
    if lines:
        check("all_saved_lines_partly_constrained_vs_native_seed", all(not node.Fields["isFullyConstrained"] for node in lines), not native["fully_constrained"])
        endpoint_starts = {row["start_id"] for row in line_data}
        endpoint_ends = {row["end_id"] for row in line_data}
        check("shared_endpoint_closed_perimeter", endpoint_starts == endpoint_ends and len(endpoint_starts) == len(lines), True)
    constraint_data = []
    for node in constraints:
        operands = LinkedNodes(graph, node, "geometries")
        constraint_data.append({"id": node.Identity, "constraint_type": node.Fields["constraintType"], "operand_ids": [item.Identity for item in operands], "fields": tree(node.Fields), "subjects": tree(node.Frame.Subjects), "metadata": tree(node.Frame.Metadata)})
    dimension_data = []
    for node in dimensions:
        binding = graph.Resolve(node.Fields["dcParameter"])
        parameter = graph.Resolve(binding.Fields["parameter"])
        matches = [item for item in native["dimensions"] if item["parameter"] == parameter.Fields["userName"]]
        check(node.Identity + "/named_native_dimension", len(matches), 1)
        check(node.Identity + "/driving", not parameter.Fields["isDriven"], matches[0]["driving"])
        check(node.Identity + "/native_expression", parameter.Fields["expression"], matches[0]["expression"])
        dimension_data.append({"id": node.Identity, "class": node.ClassName, "constraint_type": node.Fields["constraintType"], "operand_ids": [item.Identity for item in LinkedNodes(graph, node, "geometries")], "binding_id": binding.Identity, "parameter_id": parameter.Identity, "parameter_name": parameter.Fields["userName"], "parameter_value_internal": parameter.Fields["value"], "binding_owner_id": graph.Resolve(binding.Fields["rrOwnerFeature"]).Identity, "driving": not parameter.Fields["isDriven"], "fields": tree(node.Fields), "subjects": tree(node.Frame.Subjects), "metadata": tree(node.Frame.Metadata)})
    return {"sketch_id": seed.Identity, "feature_id": owner.Identity, "native_fully_constrained": native["fully_constrained"], "child_class_counts": dict(Counter(node.ClassName for node in children)), "constraint_codes": dict(Counter(str(node.Fields["constraintType"]) for node in constraints)), "points": point_data, "lines": line_data, "circles": [{"id": node.Identity, "fields": tree(node.Fields)} for node in circles], "constraints": constraint_data, "dimensions": dimension_data, "model_to_sketch_frame": tree(graph.Resolve(seed.Fields["UCS"]).Fields), "checks": checks}


def inspect_sdk_seed(path, proof):
    from convert.Formats.Fusion.DocumentRead import ReadFusionDoc

    document = ReadFusionDoc(path)
    sketches = [item for item in document.sketches if item.name == "SeedProfile"]
    if len(sketches) != 1:
        raise ValueError("SDK seed sketch must resolve uniquely")
    sketch = sketches[0]
    entities = {item.provenance.native_id: item for item in sketch.entities if item.provenance is not None}
    parameters = {item.id: item for item in document.parameters}
    relations = {item.provenance.native_id: item for item in sketch.constraints if item.provenance is not None}
    checks = []

    def check(field, actual, expected):
        equal = same(actual, expected)
        checks.append({"field": field, "actual": tree(actual), "expected": tree(expected), "equal": equal})
        if not equal:
            raise ValueError("SDK seed projection differs from native graph: " + field)

    check("SDK seed entity count", len(sketch.entities), len(proof["points"]) + len(proof["lines"]) + len(proof["circles"]))
    check("SDK seed relation count", len(sketch.constraints), len(proof["constraints"]) + len(proof["dimensions"]))
    for native in proof["points"]:
        entity = entities[native["id"].split(":")[-1]]
        check(native["id"] + "/SDK point", [entity.geometry.point.x, entity.geometry.point.y], native["point_mm"][:2])
        check(native["id"] + "/SDK fixed", entity.fixed, native["fixed"])
        check(native["id"] + "/SDK origin helper", entity.construction, native["origin"])
        check(native["id"] + "/SDK native flag", entity.attributes.get("fusion.native_is_fully_constrained"), native["fully_constrained"])
    for native in proof["lines"]:
        entity = entities[native["id"].split(":")[-1]]
        check(native["id"] + "/SDK start", [entity.geometry.start.x, entity.geometry.start.y], native["start_mm"][:2])
        check(native["id"] + "/SDK end", [entity.geometry.end.x, entity.geometry.end.y], native["end_mm"][:2])
        check(native["id"] + "/SDK fixed", entity.fixed, native["fixed"])
        check(native["id"] + "/SDK native flag", entity.attributes.get("fusion.native_is_fully_constrained"), native["fully_constrained"])
    kinds = {1: "coincident", 4194304: "distance_x", 8388608: "distance_y", 65536: "diameter"}
    for native in proof["constraints"] + proof["dimensions"]:
        relation = relations[native["id"].split(":")[-1]]
        expected_ids = ["fusion-sketch-entity-" + identity.split(":")[-1] for identity in native["operand_ids"]]
        check(native["id"] + "/SDK kind", relation.kind, kinds[native["constraint_type"]])
        check(native["id"] + "/SDK exact operands", [reference.entity_id for reference in relation.references], expected_ids)
        if "parameter_id" in native:
            parameter = parameters[relation.parameter_id]
            check(native["id"] + "/SDK parameter identity", parameter.provenance.native_id, native["parameter_id"].split(":")[-1])
            check(native["id"] + "/SDK parameter name", parameter.name, native["parameter_name"])
            check(native["id"] + "/SDK parameter value", parameter.value.value, native["parameter_value_internal"])
            check(native["id"] + "/SDK driving", relation.driving, native["driving"])
    for native in proof["circles"]:
        entity = entities[native["id"].split(":")[-1]]
        check(native["id"] + "/SDK native flag", entity.attributes.get("fusion.native_is_fully_constrained"), native["fields"]["isFullyConstrained"])
    return {"seed_fragment": tree(sketch), "checks": checks, "whole_document_diagnostic_codes": [item.code for item in document.diagnostics], "whole_document_qualified": False}


def research_graph(model):
    from convert.adapters.Fusion.Native.Graph.BuildGraph import ClassBases
    from convert.adapters.Fusion.Native.Graph.DesignNames import DesignNames
    from convert.adapters.Fusion.Native.Graph.NativeGraph import NativeGraph
    from convert.adapters.Fusion.Native.Graph.NativeNode import NativeNode
    from convert.adapters.Fusion.Native.Graph.ReadNames import ReadNames
    from convert.Formats.Fusion.DocumentCodec.Records.NativeAuxiliary import KAuxiliarySchemas

    auxiliary = {entry.ClassGuid.upper() for entry in KAuxiliarySchemas}
    catalog = {entry.Value.ClassGuid.upper(): entry for entry in ReadNames()}
    bases = {entry.NameValue: ClassBases(entry, catalog) for entry in catalog.values()}
    nodes = {}
    unknown = []
    for segment in model.Segments:
        names = DesignNames(segment)
        segment_id = segment.Metadata.Header.SegmentId
        for record in segment.Records:
            if not record.IsPrimary:
                continue
            groups = tuple(group for item in segment.Records if item.ObjectId == record.ObjectId for group in item.Groups)
            guid = groups[0].ClassGuid.upper()
            declaration = catalog.get(guid)
            name = declaration.NameValue if declaration is not None else names.get(guid)
            if name is None and guid in auxiliary and segment_id != 0:
                name = "VisualAnalysesBrowserEntry"
            if name is None:
                name = "unqualified-class:" + guid
                unknown.append({"segment": segment_id, "object_id": record.ObjectId, "guid": guid})
            bases.setdefault(name, ())
            nodes[(segment_id, record.ObjectId)] = NativeNode(segment_id, record.ObjectId, name, groups, record.Frame)
    return NativeGraph(nodes, bases), unknown


def shell_metrics(shell):
    volume = 0.0
    moment = [0.0, 0.0, 0.0]
    for ring in shell.Rings:
        points = [shell.PointsCm[index] for index in ring]
        for index in range(1, len(points) - 1):
            a, b, c = points[0], points[index], points[index + 1]
            cross = (b[1] * c[2] - b[2] * c[1], b[2] * c[0] - b[0] * c[2], b[0] * c[1] - b[1] * c[0])
            amount = sum(a[axis] * cross[axis] for axis in range(3)) / 6
            volume += amount
            for axis in range(3):
                moment[axis] += amount * (a[axis] + b[axis] + c[axis]) / 4
    if not same(volume, shell.VolumeCm3):
        raise ValueError("Independent planar integration differs from typed shell volume")
    return {"body_reference": shell.BodyRef, "entity_tag": shell.EntityTag, "state_id": shell.StateId, "vertices": len(shell.VertexRefs), "edges": len({tuple(sorted((ring[index], ring[(index + 1) % len(ring)]))) for ring in shell.Rings for index in range(len(ring))}), "faces": len(shell.FaceRefs), "volume_mm3": volume * 1000, "center_mm": [value / volume * 10 for value in moment], "bounds_mm": [[min(point[axis] for point in shell.PointsCm) * 10 for axis in range(3)], [max(point[axis] for point in shell.PointsCm) * 10 for axis in range(3)]]}


def inspect_geometry(model, truth):
    from convert.Formats.Fusion.BrepCodec.Journal.JournalModel import JournalModel
    from convert.Formats.Fusion.BrepCodec.Journal.Planar.ReadPlanarState import ReadPlanarState

    histories = []
    body_metrics = []
    for index, body in enumerate(model.Bodies):
        history = body.History
        item = {"index": index, "history_type": type(history).__name__}
        if isinstance(history, JournalModel):
            item["current_state"] = history.Stream.CurrentStateId
            item["states"] = [state.StateId for state in history.States]
            try:
                metrics = [shell_metrics(shell) for shell in ReadPlanarState(history, history.Stream.CurrentStateId)]
                item["planar_projection"] = {"status": "projected", "bodies": metrics}
                body_metrics.extend(metrics)
            except (ValueError, TypeError, IndexError, KeyError) as error:
                item["planar_projection"] = {"status": "refused", "error": str(error)}
        histories.append(item)
    count = len(body_metrics)
    volume = sum(body["volume_mm3"] for body in body_metrics)
    center = [sum(body["center_mm"][axis] * body["volume_mm3"] for body in body_metrics) / volume for axis in range(3)] if volume else None
    all_projected = bool(histories) and all(item.get("planar_projection", {}).get("status") == "projected" for item in histories)
    bounds = [[min(body["bounds_mm"][0][axis] for body in body_metrics) for axis in range(3)], [max(body["bounds_mm"][1][axis] for body in body_metrics) for axis in range(3)]] if body_metrics else None
    remaining = list(truth["native_final_bodies"])
    per_body_matches = []
    for body in body_metrics:
        matches = [native for native in remaining if same(body["bounds_mm"], native["bounding_box_mm"]) and same(body["volume_mm3"], native["volume_mm3"]) and body["faces"] == native["faces"] and body["edges"] == native["edges"] and body["vertices"] == native["vertices"]]
        per_body_matches.append(len(matches) == 1)
        if len(matches) == 1:
            remaining.remove(matches[0])

    return {"histories": histories, "snapshots": [{"snapshot_type": type(item.Snapshot).__name__, "entity_types": dict(Counter(type(entity).__name__ for entity in getattr(item.Snapshot, "Entities", ())))} for item in model.Snapshots], "all_history_bodies_planar_projected": all_projected, "derived_body_count": count, "native_body_count": truth["native_final_body_count"], "derived_volume_mm3": volume if all_projected else None, "native_volume_mm3": truth["native_final_volume_mm3"], "derived_center_mm": center if all_projected else None, "native_center_mm": truth["native_final_center_mm"], "derived_bounds_mm": bounds if all_projected else None, "native_bounds_mm": truth["native_final_bounds_mm"], "per_body_native_topology_bounds_volume_match": all_projected and all(per_body_matches) and not remaining, "native_count_volume_center_bounds_topology_match": all_projected and count == truth["native_final_body_count"] and same(volume, truth["native_final_volume_mm3"]) and same(center, truth["native_final_center_mm"]) and same(bounds, truth["native_final_bounds_mm"]) and all(per_body_matches) and not remaining, "qualification": "geometry probe only; feature semantics, snapshot consistency, native output acceptance and same-family holdouts remain open"}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[3])
    parser.add_argument("--scope", type=Path, default=Path(__file__).with_name("InputScope.json"))
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    root = args.root.resolve()
    output = args.output.resolve()
    if output.exists() or output.is_relative_to(root):
        raise ValueError("Choose an unused output outside the checkout")
    runner_hash = digest(Path(__file__))
    scope_raw = args.scope.read_bytes()
    scope = json.loads(scope_raw)
    if scope["schema_version"] != 1 or len(scope["inputs"]) != 18:
        raise ValueError("Expected the fixed18archive scope")
    sources = {path.relative_to(root).as_posix(): digest(path) for path in (root / "src").rglob("*") if path.suffix in {".py", ".json"}}
    revision = subprocess.check_output(["git", "-C", str(root), "rev-parse", "HEAD"], text=True).strip()
    sys.path.insert(0, str(root / "src"))
    from convert.Formats.Fusion.DocumentCodec.ReadDocument import ReadDocument

    results = []
    for item in scope["inputs"]:
        path = (root / item["path"]).resolve()
        if not path.is_relative_to(root) or digest(path) != item["sha256"]:
            raise ValueError("Input differs from frozen native scope: " + item["path"])
        model = ReadDocument(path.read_bytes())
        graph, unknown = research_graph(model)
        seed = inspect_seed(graph, item["native_observation"])
        results.append({"unqualified_class_inventory": unknown,"path": item["path"], "sha256": item["sha256"], "recipe": item["native_observation"]["recipe"], "seed": seed, "sdk_seed": inspect_sdk_seed(path, seed), "geometry": inspect_geometry(model, item["native_observation"])})
    if sources != {path.relative_to(root).as_posix(): digest(path) for path in (root / "src").rglob("*") if path.suffix in {".py", ".json"}}:
        raise ValueError("Source changed during inspection")
    if digest(Path(__file__)) != runner_hash or args.scope.read_bytes() != scope_raw:
        raise ValueError("Inspection program or native scope changed during inspection")
    report = {"schema_version": 1, "runner_sha256": runner_hash, "python_version": sys.version, "source_revision": revision, "source_files_sha256": sha256(json.dumps(sources, sort_keys=True).encode()).hexdigest(), "input_scope_sha256": sha256(scope_raw).hexdigest(), "inputs": len(results), "checks": sum(len(item["seed"]["checks"]) for item in results), "sdk_seed_checks": sum(len(item["sdk_seed"]["checks"]) for item in results), "native_geometry_matches": sum(item["geometry"]["native_count_volume_center_bounds_topology_match"] for item in results), "results": results, "strict_decode_qualified": False, "fully_decoded_features": 0}
    output.mkdir(parents=True)
    (output / "Inspection.json").write_text(json.dumps(report, indent=2) + "\n")
    (output / "SourcePins.json").write_text(json.dumps(sources, indent=2) + "\n")
    print(json.dumps({key: report[key] for key in ("inputs", "checks", "sdk_seed_checks", "native_geometry_matches", "strict_decode_qualified", "fully_decoded_features")}))


if __name__ == "__main__":
    main()
