import argparse
from dataclasses import fields, is_dataclass, replace
from hashlib import sha256
import json
from math import isclose
from pathlib import Path
import subprocess
import sys


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def record_fields(record):
    return {field.FieldName: field.Value for group in record.Groups for field in group.Fields}


def vector(value):
    values = {field.FieldName: field.Value for field in value.Fields}
    return [values[name] for name in ("x", "y", "z")]


def tree(value):
    if is_dataclass(value):
        return {field.name: tree(getattr(value, field.name)) for field in fields(value)}
    if isinstance(value, bytes):
        return {"unresolved_bytes": len(value), "sha256": sha256(value).hexdigest()}
    if isinstance(value, (tuple, list)):
        return [tree(item) for item in value]
    if isinstance(value, dict):
        return {name: tree(item) for name, item in value.items()}
    return value


def same(actual, expected):
    if type(actual) in (float, int) and type(expected) in (float, int):
        return isclose(actual, expected, rel_tol=1e-10, abs_tol=1e-6)
    if isinstance(actual, list) and isinstance(expected, list):
        return len(actual) == len(expected) and all(same(a, b) for a, b in zip(actual, expected, strict=True))
    return actual == expected


def correlate(model, expected, schemas):
    segments = [segment for segment in model.Segments if segment.Metadata.Header.SegmentId == 0]
    if len(segments) != 1:
        raise ValueError("correlation requires one design segment")
    segment = segments[0]
    records = {record.ObjectId: replace(record, Groups=tuple(group for item in segment.Records if item.ObjectId == record.ObjectId for group in item.Groups)) for record in segment.Records if record.IsPrimary}
    declarations = {entry.ClassGuid: entry for entry in segment.Metadata.Classes}
    by_class = {}
    for record in records.values():
        by_class.setdefault(record.Groups[0].ClassGuid, []).append(record)

    def one(guid):
        found = by_class.get(guid, [])
        if len(found) != 1:
            raise ValueError("correlation requires exactly one requested feature: " + guid)
        return found[0]

    def resolve(reference):
        if reference is None or not hasattr(reference, "ObjectId") or reference.ObjectId not in records:
            raise ValueError("missing local semantic reference")
        return records[reference.ObjectId]

    def history_name(record):
        values = record_fields(record)
        name = values.get("featureUserName", "")
        if not name and values.get("rSketch") is not None:
            name = record_fields(resolve(values["rSketch"]))["userName"]
        return name or values.get("featureBaseName", "")

    checks = []

    def check(name, actual, wanted):
        equal = same(actual, wanted)
        checks.append({"field": name, "actual": tree(actual), "expected": tree(wanted), "equal": equal})
        if not equal:
            raise ValueError("native field correlation differs: " + name)

    feature = one(expected["feature_guid"])
    feature_fields = record_fields(feature)
    actual_version = declarations[feature.Groups[0].ClassGuid].SchemaVersion
    check("feature_schema_version", actual_version, expected["feature_version"])
    chains = []
    if expected["recipe"] == "hole-simple":
        references = {"diameter_mm": feature_fields["rHoleDiameter"], "hole_depth_mm": feature_fields["rHoleDepth"]}
    elif expected["recipe"] == "chamfer-distance-distance":
        chamfers = feature_fields["rChamferData"].Items
        if len(chamfers) != 1:
            raise ValueError("correlation supports exactly one chamfer edge set")
        data = resolve(chamfers[0])
        data_fields = record_fields(data)
        references = {"distance_x_mm": data_fields["chamferDistanceOneParam"], "distance_y_mm": data_fields["chamferDistanceTwoParam"]}
    else:
        raise ValueError("unsupported semantic correlation recipe")
    parameters = [record for record in records.values() if schemas.get(record.Groups[0].ClassGuid) == "Parameter"]
    for name, reference in references.items():
        binding = resolve(reference)
        binding_fields = record_fields(binding)
        parameter = resolve(binding_fields["parameter"])
        parameter_fields = record_fields(parameter)
        users = [record for record in parameters if record_fields(record)["userName"] == parameter_fields["expression"]]
        if len(users) != 1:
            raise ValueError("driving expression does not resolve uniquely to a user parameter")
        user = users[0]
        user_fields = record_fields(user)
        native = expected["definition"]["parameters"][name]
        for label, actual, wanted in (
            ("binding_value", binding_fields["value"], native["value_internal"]),
            ("parameter_value", parameter_fields["value"], native["value_internal"]),
            ("user_value", user_fields["value"], native["value_internal"]),
            ("expression", parameter_fields["expression"], native["expression"]),
            ("unit", parameter_fields["unit"], native["unit"]),
            ("parameter_name", parameter_fields["userName"], native["name"]),
            ("owner_feature", binding_fields["rrOwnerFeature"].ObjectId, feature.ObjectId),
        ):
            check(name + "/" + label, actual, wanted)
        chains.append({"parameter": name, "feature_reference": tree(reference), "binding_id": binding.ObjectId, "binding_guid": binding.Groups[0].ClassGuid, "binding_fields": tree(binding_fields), "model_parameter_id": parameter.ObjectId, "model_parameter_fields": tree(parameter_fields), "user_parameter_id": user.ObjectId, "user_parameter_fields": tree(user_fields)})
    if expected["recipe"] == "hole-simple":
        origins = feature_fields["rDRMultipleOrigins"].Items
        if len(origins) != 1:
            raise ValueError("correlation requires one hole origin")
        origin = resolve(origins[0])
        normal = resolve(feature_fields["rDRNormal"])
        tip = resolve(feature_fields["rTipAngle"])
        line = {field.FieldName: field.Value for field in record_fields(normal)["line3d"].Fields}
        other = {"origin_id": origin.ObjectId, "origin_mm": [value * 10 for value in vector(record_fields(origin)["point3d"])], "normal_id": normal.ObjectId, "stored_normal": vector(line["parametricDirection"]), "native_direction": expected["definition"]["direction"], "isFlipDir": feature_fields["isFlipDir"], "tip_angle_radians": record_fields(tip)["value"], "bThroughAll": feature_fields["bThroughAll"], "target_data_refs": tree(feature_fields["targetDataRefs"])}
        check("position_mm", other["origin_mm"], expected["definition"]["position_mm"])
        check("tip_angle_radians", other["tip_angle_radians"], expected["definition"]["tip_angle"]["value_internal"])
        check("hole_type", feature_fields["holeType"], expected["definition"]["hole_type"])
        check("tap_type", feature_fields["HoleTapType"], expected["definition"]["tap_type"])
        boundaries = ["generic support orientation and isFlipDir-to-direction relation are unqualified", "target face and ASMRecipe selection topology require independent proof", "flat blind baseline only; other tip and termination modes remain unqualified"]
    else:
        other = {"data_id": data.ObjectId, "data_guid": data.Groups[0].ClassGuid, "fields": tree(data_fields), "global_isTangentPropagation": feature_fields["isTangentPropagation"], "native_input_edges_mm": expected["definition"]["input_edges"]}
        check("is_flipped", data_fields["bflip"], expected["definition"]["is_flipped"])
        check("tangent_chain", data_fields["bIsComputeChain"], expected["definition"]["tangent_chain"])
        boundaries = ["selected BrepRef/ASMRecipe edge mapping to final topology requires independent proof", "global isTangentPropagation and edge-set bIsComputeChain are distinct", "two-distance single-edge baseline only; other chamfer modes remain unqualified"]
    bodies = [record for record in records.values() if schemas.get(record.Groups[0].ClassGuid) == "Body"]
    if len(bodies) != 1:
        raise ValueError("correlation requires one saved body cache")
    cache = {field.FieldName: field.Value for group in record_fields(bodies[0])["cache"].Groups for field in group.Fields}
    check("saved_mass_cache/volume_mm3", cache["volume"] * 1000, expected["volume_mm3"])
    check("saved_mass_cache/center_mm", [value * 10 for value in vector(cache["cog"])], expected["center_of_mass_mm"])
    order_nodes = [record for record in records.values() if schemas.get(record.Groups[0].ClassGuid) == "DcCreationOrderFeatures"]
    if len(order_nodes) != 1:
        raise ValueError("correlation requires unique saved creation order")
    order = [resolve(reference) for reference in record_fields(order_nodes[0])["representationFeatures"].Items]
    check("native_feature_history", [history_name(record) for record in order], expected["feature_history"])
    opaque = [{"segment": entry.Metadata.Header.SegmentId, "record_id": record.ObjectId, "class_guid": group.ClassGuid, "bytes": len(group.Opaque), "sha256": sha256(group.Opaque).hexdigest()} for entry in model.Segments for record in entry.Records for group in record.Groups if group.Opaque is not None]
    geometric = [record for record in records.values() if schemas.get(record.Groups[0].ClassGuid) == "SketchGeomConstraint"]
    dimensions = [record for record in records.values() if schemas.get(record.Groups[0].ClassGuid) == "FusionSketchLinearDim"]
    check("seed/geometric_constraint_count", len(geometric), expected["seed_geometric_constraints"])
    check("seed/linear_dimension_count", len(dimensions), expected["seed_linear_dimensions"])
    boundaries += ["source seed has one coincidence and two driving dimensions; do not invent four axis constraints", "final JournalModel/snapshot geometry has not been projected or independently rebuilt by this command", "saved mass-cache equality is correlation evidence, not a derived geometry rule", "native API attributes and every other opaque span remain explicit prerequisites", "no same-family heldout feature projection acceptance is claimed"]
    return {"feature_guid": feature.Groups[0].ClassGuid, "feature_version": actual_version, "feature_id": feature.ObjectId, "feature_fields": tree(feature_fields), "parameter_chains": chains, "other_semantics": other, "seed_constraint_codes": [record_fields(record)["constraintType"] for record in geometric], "source_history": [{"id": record.ObjectId, "class": schemas.get(record.Groups[0].ClassGuid), "name": history_name(record)} for record in order], "brep_history_types": [type(body.History).__name__ for body in model.Bodies], "snapshot_types": [type(snapshot.Snapshot).__name__ for snapshot in model.Snapshots], "opaque_spans": opaque, "unsupported_boundaries": boundaries, "checks": checks, "correlation_passed": True, "strict_decode_qualified": False, "fully_decoded_feature": False}


def main():
    parser = argparse.ArgumentParser(description="Correlate six campaign native feature graphs with saved API measurements; never qualify a strict decode")
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[3])
    parser.add_argument("--ground-truth", type=Path, default=Path(__file__).with_name("GroundTruth.json"))
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    root = args.root.resolve()
    output = args.output.resolve()
    if output.exists() or output.is_relative_to(root):
        raise ValueError("choose an unused output directory outside the checkout")
    truth_raw = args.ground_truth.read_bytes()
    if len(truth_raw) > 1024 * 1024:
        raise ValueError("correlation manifest exceeds its byte limit")
    truth = json.loads(truth_raw)
    if truth["schema"] != 1 or len(truth["cases"]) != 6:
        raise ValueError("expected the bounded six-file correlation manifest")
    initial_revision = subprocess.check_output(["git", "-C", str(root), "rev-parse", "HEAD"], text=True).strip()
    initial_sources = {path.relative_to(root).as_posix(): digest(path) for path in (root / "src").rglob("*.py") if path.is_file()}
    initial_data = {path.relative_to(root).as_posix(): digest(path) for path in (root / "src/convert/Formats/Fusion").rglob("*") if path.is_file() and path.suffix not in (".py", ".pyc") and "__pycache__" not in path.parts}
    sys.path.insert(0, str(root / "src"))
    from convert.Formats.Fusion.DocumentCodec.ReadDocument import ReadDocument
    from convert.adapters.Fusion.Native.Graph.ReadNames import ReadNames

    schemas = {entry.Value.ClassGuid: entry.NameValue for entry in ReadNames()}
    results = []
    for case in truth["cases"]:
        input_path = root / case["path"]
        path = input_path.resolve()
        if not path.is_relative_to(root / "re/CadCampaign20261204/FusionNative/Inputs") or input_path.is_symlink():
            raise ValueError("unexpected native correlation input path")
        payload = path.read_bytes()
        if len(payload) > 64 * 1024 * 1024 or sha256(payload).hexdigest() != case["sha256"]:
            raise ValueError("native correlation input changed")
        result = correlate(ReadDocument(payload), case, schemas)
        results.append({"file": case["path"], "sha256": case["sha256"], "recipe": case["recipe"], **result})
    source_pins = {}
    for module in list(sys.modules.values()):
        path = getattr(module, "__file__", None)
        if path:
            path = Path(path).resolve()
            if path.is_file() and path.is_relative_to(root / "src"):
                source_pins[path.relative_to(root).as_posix()] = digest(path)
    data_pins = {path.relative_to(root).as_posix(): digest(path) for path in (root / "src/convert/Formats/Fusion").rglob("*") if path.is_file() and path.suffix not in (".py", ".pyc") and "__pycache__" not in path.parts}
    revision = subprocess.check_output(["git", "-C", str(root), "rev-parse", "HEAD"], text=True).strip()
    if revision != initial_revision or data_pins != initial_data or any(initial_sources.get(path) != value for path, value in source_pins.items()):
        raise ValueError("reader source or data changed during correlation")
    report = {"schema": 1, "status": "correlation_passed; strict feature decoding remains unfinished", "reader_revision": revision, "tool_sha256": digest(Path(__file__)), "ground_truth_sha256": sha256(truth_raw).hexdigest(), "native_report_pins": truth["native_reports"], "source_pins": dict(sorted(source_pins.items())), "decoder_data_pins": dict(sorted(data_pins.items())), "cases": results, "totals": {"files": len(results), "checks": sum(len(result["checks"]) for result in results), "all_equal": True, "opaque_payload_bytes": sum(span["bytes"] for result in results for span in result["opaque_spans"]), "strict_decoded_features": 0, "native_calls": 0, "heldout_feature_generalization": False}}
    output.mkdir()
    for result in results:
        (output / (Path(result["file"]).stem + ".Correlation.json")).write_text(json.dumps(result, indent=2, allow_nan=False) + "\n")
    raw = (json.dumps(report, indent=2, allow_nan=False) + "\n").encode()
    (output / "CorrelationReport.json").write_bytes(raw)
    (output / "Receipt.json").write_text(json.dumps({"schema": 1, "report_sha256": sha256(raw).hexdigest(), "tool_sha256": report["tool_sha256"], "reader_revision": revision, "ground_truth_sha256": report["ground_truth_sha256"], "strict_decode_qualified": False}, indent=2) + "\n")
    print(json.dumps({"report_sha256": sha256(raw).hexdigest(), **report["totals"]}))


if __name__ == "__main__":
    main()
