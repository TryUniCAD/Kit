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
    "ExplodedViewsFolder", "Attribute", "ICEFolder",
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
            for item in document.feature_timeline
            if FeatureType(item) not in METADATA_TYPES and not EmptySheetMetalMaster(item)]


def NativeRows(native):
    return [item for item in native["features"] if item["type"] not in METADATA_TYPES]


def PointEqual(left, right):
    return len(left) == len(right) == 3 and all(math.isclose(a, b, rel_tol=1e-9, abs_tol=1e-6) for a, b in zip(left, right))


def NativeSpan(provenance, stream, kind):
    if provenance is None or provenance.adapter != "solidworks.sldprt" or len(provenance.spans) != 1:
        return None
    span = provenance.spans[0]
    return span if span.stream == stream and span.record_kind == kind and span.length > 0 else None


def EmptySheetMetalMaster(item):
    return (
        item.attributes.get("solidworks.empty_sheet_metal_master") is True
        and getattr(item.definition, "object_data", {}).get("native_class") == "moSheetMetalMaster_c"
        and NativeSpan(item.provenance, "Contents/Config-0", "typed-empty-sheet-metal-master") is not None
    )


def RectPointAlias(source, point, incidence, sketch):
    identity = source.attributes.get("native_point_id")
    span = NativeSpan(source.provenance, "Contents/Config-0-ResolvedFeatures", "sketch-point")
    if not isinstance(identity, (list, tuple)) or len(identity) != 2 or span is None:
        return None
    slot, point_id = identity
    if type(slot) is not int or type(point_id) is not int or slot < 0 or point_id < 0:
        return None
    owner = sketch.id.removeprefix("sldprt:sketch:")
    if source.attributes.get("object_index") != point_id or source.provenance.native_id != f"{owner}:{point_id}":
        return None
    positions = incidence.get(slot, ())
    matches = {position for position in positions if PointEqual(point, position)}
    return next(iter(matches)) if len(matches) == 1 else None


def SyntheticEndpointJoin(source, value, lines, profile_joins):
    if (source.attributes != {"inferred": True} or source.provenance is not None
            or source.parameter_id is not None or not source.driving or source.suppressed
            or value["kind"] != "coincident" or len(source.references) != 2):
        return False
    first, second = source.references
    pair = frozenset((ref.entity_id, ref.point) for ref in (first, second))
    if (first.entity_id == second.entity_id
            or first.entity_id not in lines or second.entity_id not in lines
            or pair not in profile_joins):
        return False
    positions = [lines[ref.entity_id]["geometry"][ref.point + "_mm"] for ref in (first, second)]
    if not PointEqual(*positions):
        return False
    profile_joins.remove(pair)
    return True


def SketchProjection(sketch, entities, relations, gaps):
    lines = {}
    endpoints = {}
    incidence = {}
    for source in sketch.entities:
        entity = entities[source.id]
        if entity is None or entity["owner"] != sketch.name or entity["kind"] != "line":
            continue
        lines[source.id] = entity
        positions = [tuple(entity["geometry"][label]) for label in ("start_mm", "end_mm")]
        for position in positions:
            endpoints[position] = {"kind": "point", "owner": sketch.name, "geometry": {"point_mm": list(position)}, "construction": False, "fixed": False}
        slots = source.attributes.get("native_point_indices")
        if (NativeSpan(source.provenance, "Contents/Config-0-ResolvedFeatures", "sketch-profile-line") is not None
                and isinstance(slots, (list, tuple)) and len(slots) == 2
                and all(type(slot) is int and slot >= 0 for slot in slots) and slots[0] != slots[1]):
            for slot in slots:
                # The serialized slot order can differ from public loop orientation.
                positions_for_slot = incidence.setdefault(slot, set(positions))
                positions_for_slot.intersection_update(positions)
    represented = set()
    result = []
    for source in sketch.entities:
        value = entities[source.id]
        if value is None or value["owner"] != sketch.name:
            continue
        if value["kind"] == "point":
            position = RectPointAlias(source, value["geometry"]["point_mm"], incidence, sketch)
            if position is not None:
                represented.add(position)
                value = {**value, "construction": False}
        result.append(value)
    for position, entity in endpoints.items():
        if position not in represented:
            result.append(entity)
    authored = []
    profile_joins = {
        frozenset(((current, "end"), (following, "start")))
        for loop in sketch.closed_profile_entity_ids
        for current, following in zip(loop, (*loop[1:], *loop[:1]))
    }
    for source, value in zip(sketch.constraints, relations):
        if source.attributes.get("inferred") is True:
            if not SyntheticEndpointJoin(source, value, lines, profile_joins):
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
