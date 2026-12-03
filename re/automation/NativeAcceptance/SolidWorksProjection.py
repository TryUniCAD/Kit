import math


TYPE_NAMES = {
    "Comments": "CommentsFolder", "Favorites": "FavoriteFolder",
    "History": "HistoryFolder", "Selection Sets": "SelectionSetFolder",
    "Sensors": "SensorFolder", "Design Binder": "DocsFolder",
    "Annotations": "DetailCabinet", "Notes": "NotesAreaFtrFolder",
    "Surface Bodies": "SurfaceBodyFolder", "Solid Bodies": "SolidBodyFolder",
    "Markups": "InkMarkupFolder", "Equations": "EqnFolder",
    "SOLIDWORKS Materials": "MaterialFolder", "Plane": "RefPlane",
    "Sketch": "ProfileFeature", "Lights and Cameras": "EnvFolder",
    "Ambient": "AmbientLight", "Directional": "DirectionLight",
    "Exploded Views": "ExplodedViewsFolder",
}
METADATA_TYPES = frozenset({
    "CommentsFolder", "FavoriteFolder", "HistoryFolder", "SelectionSetFolder",
    "SensorFolder", "DocsFolder", "DetailCabinet", "NotesAreaFtrFolder",
    "SurfaceBodyFolder", "SolidBodyFolder", "InkMarkupFolder", "EqnFolder",
    "MaterialFolder", "EnvFolder", "AmbientLight", "DirectionLight",
    "ExplodedViewsFolder", "FtrFolder", "Attribute", "ICEFolder",
    "AnnotationView", "NotesArea",
})


def FeatureType(item):
    raw = item.attributes.get("native_type", "")
    data = getattr(item.definition, "object_data", {})
    native_class = data.get("native_class", "")
    if native_class.startswith("mo") and native_class.endswith("_c"):
        return native_class[2:-2]
    if raw.startswith("mo") and raw.endswith("_c"):
        return raw[2:-2]
    return TYPE_NAMES.get(raw, raw)


def FeatureRows(document):
    return [{"name": item.name, "suppressed": item.suppressed, "type": FeatureType(item)}
            for item in document.feature_timeline if FeatureType(item) not in METADATA_TYPES]


def NativeRows(native):
    return [item for item in native["features"] if item["type"] not in METADATA_TYPES]


def PointEqual(left, right):
    return len(left) == len(right) == 3 and all(math.isclose(a, b, rel_tol=1e-9, abs_tol=1e-6) for a, b in zip(left, right))


def SketchProjection(sketch, entities, relations, gaps):
    local = [value for value in entities.values() if value is not None and value["owner"] == sketch.name]
    endpoints = {}
    for entity in local:
        if entity["kind"] == "line":
            for label in ("start_mm", "end_mm"):
                point = entity["geometry"][label]
                endpoints[tuple(point)] = {"kind": "point", "owner": sketch.name, "geometry": {"point_mm": point}, "construction": False, "fixed": False}
    points = []
    result = []
    for source in sketch.entities:
        value = entities[source.id]
        if value is None or value["owner"] != sketch.name:
            continue
        if value["kind"] == "point":
            point = value["geometry"]["point_mm"]
            points.append(point)
            if source.attributes.get("native_point_id") is not None and tuple(point) in endpoints:
                value = {**value, "construction": False}
        result.append(value)
    represented = {tuple(point) for point in points}
    for position, entity in endpoints.items():
        if position not in represented:
            result.append(entity)
    authored = []
    for source, value in zip(sketch.constraints, relations):
        if source.attributes.get("inferred") is True:
            operands = value["operands"]
            valid = value["kind"] == "coincident" and len(operands) == 2 and all(item is not None and item["kind"] == "point" and item["owner"] == sketch.name for item in operands)
            if not valid or not PointEqual(operands[0]["geometry"]["point_mm"], operands[1]["geometry"]["point_mm"]):
                gaps.append("sketch:" + sketch.name + ":inferred_endpoint_binding:" + source.id)
            continue
        authored.append(value)
    return result, authored


def ExtrudeDirection(item, document):
    direction = item.definition.direction
    if direction is None:
        sketch = next((value for value in document.sketches if value.id == item.sketch_id), None)
        plane = next((value for value in document.support_planes if sketch is not None and value.id == sketch.support_plane_id), None)
        if plane is None:
            return None
        direction = plane.transform.z_axis
    scale = -1 if item.definition.reversed else 1
    return [scale * value for value in (direction.x, direction.y, direction.z)]
