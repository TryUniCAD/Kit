from dataclasses import asdict
from math import isclose, sqrt

from convert.adapters.Fusion.Native.Graph.GraphValues import (
    ObjectFields,
    SeriesItems,
    MappingItems,
)
from convert.Formats.Fusion.BrepCodec.Journal.Attributes.TagAttrib import TagAttrib
from convert.Formats.Fusion.BrepCodec.Journal.Geometry.BodyNode import BodyNode
from convert.Formats.Fusion.BrepCodec.Journal.Geometry.FaceNode import FaceNode
from convert.Formats.Fusion.BrepCodec.Journal.Planar.MakeLiveTable import MakeLiveTable
from convert.Formats.Fusion.BrepCodec.Journal.Planar.StableRef import StableRef
from convert.Formats.Fusion.BrepCodec.Journal.Planar.BuildPlanarBody import (
    BuildPlanarBody,
)
from convert.Formats.Fusion.BrepCodec.Journal.Planar.ReadBodyFaces import ReadBodyFaces
from convert.Formats.Fusion.BrepCodec.Journal.Planar.ReadVertexPoint import (
    ReadVertexPoint,
)
from convert.Formats.Fusion.EntityCodec.Model.OptionalValue import OptionalValue
from convert.Formats.Fusion.EntityCodec.Recipes.Model.RecipeValue import RecipeValue
from convert.Formats.Fusion.EntityCodec.Recipes.Model.BoundFaceRecipe import (
    BoundFaceRecipe,
)
from convert.Formats.Fusion.EntityCodec.Recipes.Model.EdgeRecipe import EdgeRecipe
from convert.Formats.Fusion.EntityCodec.Recipes.Model.FaceRecipe import FaceRecipe


def require(condition, message):
    if not condition:
        raise ValueError(message)


def close(first, second):
    return len(first) == len(second) and all(
        isclose(a, b, rel_tol=1e-12, abs_tol=1e-8)
        for a, b in zip(first, second, strict=True)
    )


def dot(first, second):
    return sum(a * b for a, b in zip(first, second, strict=True))


def sub(first, second):
    return tuple(a - b for a, b in zip(first, second, strict=True))


def cross(a, b):
    return (
        a[1] * b[2] - a[2] * b[1],
        a[2] * b[0] - a[0] * b[2],
        a[0] * b[1] - a[1] * b[0],
    )


def tag_key(tag):
    return tag.PrimaryId, tag.OperationIds, tag.SecondaryId, tag.ApproachId


def owner_tags(table, owner):
    current = table.Entities[owner].Prefix.Attribute
    prior = -1
    seen = set()
    tags = []
    chain = []
    while current != -1:
        current = StableRef(table, current)
        require(current not in seen, "cyclic owner attribute chain")
        seen.add(current)
        node = table.Entities[current]
        require(
            node is not None and hasattr(node, "Links"),
            "attribute chain has missing or untyped link",
        )
        require(
            StableRef(table, node.Links.OwnerRef) == owner,
            "attribute belongs to another topology owner",
        )
        actual_prior = (
            -1
            if node.Links.PriorAttrib == -1
            else StableRef(table, node.Links.PriorAttrib)
        )
        require(actual_prior == prior, "attribute chain is not reciprocal")
        chain.append(
            {
                "slot": current,
                "record": table.Records[current],
                "type": type(node).__name__,
            }
        )
        if isinstance(node, TagAttrib):
            require(node.Attribute == -1, "nested generic tag attribute unsupported")
            tags.extend(node.Groups)
        prior = current
        current = node.Links.NextAttrib
    require(len(tags) == 1, "topology owner requires exactly one generic naming tag")
    return tags[0], chain


def resolve_support(model, graph):
    kind = "DcHoleFeature"
    feature = graph.OneClass(kind)
    require(
        feature.SegmentId == 0
        and feature.Fields["isActive"] is True
        and feature.Fields["isEliminated"] is False,
        "unsupported inactive or nonlocal feature",
    )
    require(
        all(
            feature.Fields[name] is False
            for name in ["isSuppressed", "isZombieFeature", "bDisabled"]
        ),
        "unsupported disabled feature",
    )
    provenance = []

    def linked(node, field, expected):
        target = graph.Resolve(node.Fields[field], node.SegmentId)
        require(
            target.ClassName == expected and target.SegmentId == node.SegmentId,
            "unexpected selected topology link " + field,
        )
        provenance.append(
            {
                "owner": node.ObjectId,
                "field": field,
                "target": target.ObjectId,
                "class": expected,
            }
        )
        return target

    def series(node, field, expected):
        values = tuple(
            graph.Resolve(ref, node.SegmentId)
            for ref in SeriesItems(node.Fields[field])
        )
        require(
            len(values) == 1
            and values[0].ClassName == expected
            and values[0].SegmentId == node.SegmentId,
            "expected one owned " + field,
        )
        provenance.append(
            {
                "owner": node.ObjectId,
                "field": field,
                "target": values[0].ObjectId,
                "class": expected,
            }
        )
        return values[0]

    nodes = linked(feature, "rParent", "DcNodes")
    require(
        feature
        in tuple(
            graph.Resolve(ref, nodes.SegmentId)
            for ref in SeriesItems(nodes.Fields["children"])
        ),
        "feature absent from parent nodes",
    )
    fragment = linked(nodes, "rParent", "DcDesignFragment")
    require(
        linked(fragment, "rNodes", "DcNodes") == nodes, "fragment node backlink differs"
    )
    component = linked(fragment, "rParent", "FusionComponent")
    require(
        linked(component, "rDesignFragment", "DcDesignFragment") == fragment,
        "component fragment backlink differs",
    )
    selection = series(feature, "targetDataRefs", "ModelDataRef")
    require(
        selection.Fields["rOwnerOccurrence"] is None
        and selection.Fields["rTargetOccurrence"] is None,
        "assembly occurrence selection unsupported",
    )
    target = series(selection, "dataRefs", "DRBody")
    origin = series(feature, "rDRMultipleOrigins", "DRPoint")
    axis = linked(feature, "rDRNormal", "DRVector")
    brep = series(origin, "dataRefs", "BrepRef")
    axis_brep = series(axis, "dataRefs", "BrepRef")
    require(
        ObjectFields(target.Fields["rScope"]) == ObjectFields(brep.Fields["rScope"]),
        "target/support scope differs",
    )
    require(
        target.Fields["refBodies"]
        == brep.Fields["refBodies"]
        == axis_brep.Fields["refBodies"],
        "target/point/axis body references differ",
    )
    require(
        ObjectFields(axis_brep.Fields["rScope"]) == ObjectFields(brep.Fields["rScope"]),
        "axis/support scope differs",
    )
    for node in [selection, target, origin, axis, brep, axis_brep]:
        require(
            linked(node, "rParentFeature", kind) == feature
            and linked(node, "rParent", "DcNodes") == nodes,
            "selection feature ownership differs",
        )
        require(
            node
            in tuple(
                graph.Resolve(ref) for ref in SeriesItems(feature.Fields["childNodes"])
            ),
            "selection absent from feature children",
        )
        require(
            node.Fields["isActive"] is True and node.Fields["isEliminated"] is False,
            "inactive selection reference",
        )
    require(
        brep.Fields["bDirReversedAgainstRefEntity"] is False
        and brep.Fields["bAlwaysRecompute"] is False,
        "unsupported selected topology reversal or recompute",
    )
    require(
        axis_brep.Fields["bDirReversedAgainstRefEntity"] is False
        and axis_brep.Fields["bAlwaysRecompute"] is False,
        "unsupported axis reference reversal/recompute",
    )
    require(
        origin.Fields["refType"] == 17
        and axis.Fields["refType"] == 19
        and axis.Fields["axisTrackType"] == 8,
        "unqualified placement reference branch",
    )
    require(
        origin.Fields["param"] == axis.Fields["param"],
        "point/axis UV parameters differ",
    )
    for node in [origin, axis, target]:
        require(
            node.Fields.get("rOwnerOccurrence") is None
            and node.Fields.get("rTargetOccurrence") is None,
            "placed reference unsupported",
        )
    scope = ObjectFields(brep.Fields["rScope"])
    require(
        scope
        == {
            "assetId": model.Asset.AssetId,
            "scopeEntityIdentifier": component.Fields["persistentId"],
            "scopeIdType": 2,
            "segmentId": component.SegmentId,
        },
        "selected recipe component scope differs",
    )
    body = series(brep, "refBodies", "DcBody")
    require(
        linked(body, "rParent", "DcDesignFragment") == fragment,
        "selected body fragment differs",
    )
    require(
        body
        in tuple(
            graph.Resolve(ref) for ref in SeriesItems(fragment.Fields["dcBodies"])
        ),
        "selected body absent from fragment",
    )
    source = linked(body, "rBody", "Body")
    require(
        body.Fields["bodyUuid"] == source.Fields["persistentId"]
        and body.Fields["isEliminated"] is False,
        "selected body identity differs",
    )
    bodies = linked(component, "rBodies", "Bodies")
    require(
        linked(source, "rParent", "Bodies") == bodies
        and linked(source, "rGroupParent", "Bodies") == bodies,
        "selected body component parent differs",
    )
    for field in ["children", "groupChildren"]:
        require(
            source
            in tuple(graph.Resolve(ref) for ref in SeriesItems(bodies.Fields[field])),
            "selected body absent from component bodies",
        )
    serializer = linked(bodies, "rBRepSerializer", "BRepHistorySerializer")
    require(
        linked(serializer, "rBodies", "Bodies") == bodies
        and serializer.Fields["rBody"] is None,
        "history serializer owner differs",
    )
    archives = [
        item
        for item in model.Bodies
        if item.PartName == "Breps.BlobParts/" + serializer.Fields["partName"]
    ]
    require(len(archives) == 1, "history archive ownership is ambiguous")
    history = archives[0].History
    start, end = feature.Fields["startModelHS"], feature.Fields["endModelHS"]
    require(
        type(start) is int
        and type(end) is int
        and start < end
        and end in {state.StateId for state in history.States},
        "invalid feature journal boundaries",
    )
    seed = linked(body, "rOwnFeature", "DcExtrudeFeature")
    require(
        seed.Fields["endModelHS"] == start,
        "selected body seed does not end at feature start state",
    )
    require(
        body
        in tuple(graph.Resolve(ref) for ref in SeriesItems(seed.Fields["dcBodies"])),
        "seed extrusion body backlink differs",
    )
    table = MakeLiveTable(history, start)
    candidates = []
    for slot in table.LiveSlots:
        node = table.Entities[slot]
        if isinstance(node, BodyNode):
            pairs = MappingItems(serializer.Fields["mapBodyId"])
            if any(
                type(p.First) is int
                and p.First == node.Prefix.EntityTag
                and p.Second == source.ObjectId
                for p in pairs
            ):
                candidates.append(slot)
    require(
        len(candidates) == 1, "serializer does not uniquely own the selected live body"
    )
    body_ref = candidates[0]
    require(
        table.Entities[body_ref].TransformRef == -1,
        "placed selected body requires explicit transform support",
    )
    shell = BuildPlanarBody(table, body_ref)
    faces = ReadBodyFaces(table, body_ref)
    body_tag, body_chain = owner_tags(table, body_ref)
    require(
        body_tag.PrimaryId.isascii()
        and body_tag.PrimaryId.isdecimal()
        and str(int(body_tag.PrimaryId)) == body_tag.PrimaryId
        and not body_tag.OperationIds
        and body_tag.ApproachId == 0,
        "unsupported selected body operation tag",
    )
    operation = int(body_tag.PrimaryId)
    manager = linked(fragment, "rFeatureIdManager", "DcFeatureIdManager")
    require(
        linked(manager, "rOwnerFragment", "DcDesignFragment") == fragment,
        "operation manager owner differs",
    )
    forward = MappingItems(manager.Fields["featureIdMap"])
    reverse = MappingItems(manager.Fields["enetityIdMap"])
    forward_pairs = [(entry.First, entry.Second) for entry in forward]
    reverse_pairs = [
        (op, entry.First) for entry in reverse for op in SeriesItems(entry.Second)
    ]
    require(
        len(set(a for a, b in forward_pairs)) == len(forward_pairs)
        and len(set(a for a, b in reverse_pairs)) == len(reverse_pairs)
        and dict(forward_pairs) == dict(reverse_pairs)
        and dict(forward_pairs).get(operation) == seed.ObjectId,
        "selected tag operation maps are not reciprocal seed ownership",
    )
    progenitors = linked(seed, "rProgenitorTable", "ProgenitorTable")
    body_progenitors = [
        (graph.Resolve(entry.First, seed.SegmentId), entry.Second)
        for entry in SeriesItems(progenitors.Fields["ProgenitorTagVec"])
        if graph.Resolve(entry.First, seed.SegmentId).ClassName == "BodyProgenitor"
    ]
    require(len(body_progenitors) == 1, "seed requires one owned body progenitor")
    progenitor, secondary = body_progenitors[0]
    occurrences = MappingItems(progenitor.Fields["featureTagOccMap"])
    require(
        progenitor.Fields["bodyUuid"] == body.Fields["bodyUuid"]
        and secondary == body_tag.SecondaryId
        and len(occurrences) == 1
        and ObjectFields(occurrences[0].First)["operationId"] == operation,
        "selected body progenitor tag ownership differs",
    )
    tag_faces = {}
    tags = []
    for face in faces:
        tag, chain = owner_tags(table, face.FaceRef)
        require(
            tag.OperationIds == (operation,)
            and tag.SecondaryId == 0
            and tag.ApproachId == 0,
            "face naming tag has unsupported operation ownership",
        )
        key = tag_key(tag)
        require(key not in tag_faces, "ambiguous body face naming tag")
        tag_faces[key] = face.FaceRef
        tags.append(
            {
                "face_slot": face.FaceRef,
                "face_record": table.Records[face.FaceRef],
                "tag": asdict(tag),
                "attribute_chain": chain,
            }
        )
    recipe_node = linked(brep, "rRecipe", "ASMRecipe")
    optional = recipe_node.Fields["m_Recipe"]
    require(
        isinstance(optional, OptionalValue) and isinstance(optional.Value, RecipeValue),
        "selected reference lacks typed ASM recipe",
    )
    recipe = optional.Value
    require(
        linked(axis_brep, "rRecipe", "ASMRecipe").Fields["m_Recipe"] == optional,
        "point/axis recipes differ",
    )
    body_recipe_node = linked(target, "rRecipe", "ASMRecipe")
    body_optional = body_recipe_node.Fields["m_Recipe"]
    from convert.Formats.Fusion.EntityCodec.Recipes.Model.BodyRecipe import BodyRecipe

    require(
        isinstance(body_optional, OptionalValue)
        and isinstance(body_optional.Value, RecipeValue),
        "target lacks typed body recipe",
    )
    body_recipe = body_optional.Value
    require(
        body_recipe.Version == 3
        and not body_recipe.LwdTags
        and isinstance(body_recipe.Payload, BodyRecipe)
        and body_recipe.Payload.PrimaryTagIndex == 0
        and body_recipe.Payload.LwdTagIndex == -1
        and len(body_recipe.Tags) == 1
        and len(body_recipe.Tags[0]) == 1,
        "unqualified body recipe",
    )
    saved_body_tag = body_recipe.Tags[0][0]
    require(
        (
            bytes(saved_body_tag.PrimaryId).decode("ascii"),
            saved_body_tag.OperationIds,
            saved_body_tag.SecondaryId,
            saved_body_tag.ApproachId,
        )
        == tag_key(body_tag),
        "target body recipe does not resolve to owned pre-feature body",
    )
    require(
        [
            (entry.First, entry.Second)
            for entry in MappingItems(target.Fields["operIdTypeMap"])
        ]
        == [(operation, 33)],
        "unqualified DRBody operation type map",
    )
    require(
        recipe.Version == 3 and not recipe.LwdTags,
        "unsupported recipe version or lightweight tags",
    )
    selected_faces = []
    for group in recipe.Tags:
        require(len(group) == 1, "composite recipe tag group unsupported")
        tag = group[0]
        primary = bytes(tag.PrimaryId).decode("ascii")
        key = (primary, tag.OperationIds, tag.SecondaryId, tag.ApproachId)
        require(key in tag_faces, "recipe tag has no owned pre-feature face")
        selected_faces.append(tag_faces[key])
    require(
        len(set(selected_faces)) == len(selected_faces),
        "duplicate recipe face operands",
    )
    uses = {}
    vertex_faces = {}
    for face in faces:
        for use in face.BoundaryUses:
            uses.setdefault(use.EdgeRef, []).append((face.FaceRef, use))
            vertex_faces.setdefault(use.StartVertex, set()).add(face.FaceRef)
    consumed_tag_indices = set()

    def face_ref(face):
        require(
            isinstance(face, (FaceRecipe, BoundFaceRecipe))
            and face.LwdTagIndex == -1
            and 0 <= face.PrimaryTagIndex < len(selected_faces),
            "unsupported indexed recipe face",
        )
        consumed_tag_indices.add(face.PrimaryTagIndex)
        return selected_faces[face.PrimaryTagIndex]

    def edge_ref(edge):
        require(
            isinstance(edge, EdgeRecipe)
            and (edge.PrimaryTagIndex, edge.LwdTagIndex, edge.ReferenceFaceIndex)
            == (-1, -1, -1)
            and len(edge.AdjacentFaces) == 2
            and len(edge.AdjacentVertices) == 2,
            "unsupported adjacency recipe edge",
        )
        pair = tuple(face_ref(value) for value in edge.AdjacentFaces)
        require(len(set(pair)) == 2, "duplicate adjacent recipe faces")
        endpoints = []
        for vertex in edge.AdjacentVertices:
            require(
                vertex.PrimaryTagIndex == -1
                and not vertex.AdjacentEdges
                and not vertex.UvOrders
                and len(vertex.AdjacentFaces) == 3,
                "unsupported recipe endpoint",
            )
            endpoint_faces = tuple(face_ref(value) for value in vertex.AdjacentFaces)
            require(
                len(set(endpoint_faces)) == 3 and set(pair) <= set(endpoint_faces),
                "recipe endpoint adjacency disagrees",
            )
            matches = [
                slot
                for slot, ownfaces in vertex_faces.items()
                if ownfaces == set(endpoint_faces)
            ]
            require(
                len(matches) == 1,
                "recipe endpoint does not resolve uniquely by face incidence",
            )
            endpoints.append(matches[0])
        require(endpoints[0] != endpoints[1], "recipe edge endpoint collapse")
        matches = [
            slot
            for slot, entries in uses.items()
            if set(face for face, use in entries) == set(pair)
            and {entries[0][1].StartVertex, entries[0][1].EndVertex} == set(endpoints)
        ]
        require(
            len(matches) == 1,
            "recipe edge does not resolve uniquely by owned face and endpoint incidence",
        )
        return {
            "edge_slot": matches[0],
            "edge_record": table.Records[matches[0]],
            "adjacent_face_slots": pair,
            "recipe_endpoint_vertex_slots": endpoints,
            "endpoints_mm": [
                [value * 10 for value in ReadVertexPoint(table, slot)]
                for slot in endpoints
            ],
        }

    result = {
        "feature_id": feature.ObjectId,
        "native_class": kind,
        "start_state": start,
        "end_state": end,
        "scope": scope,
        "body_id": body.ObjectId,
        "source_body_id": source.ObjectId,
        "body_uuid": body.Fields["bodyUuid"],
        "component_id": component.ObjectId,
        "history_part": archives[0].PartName,
        "serializer_id": serializer.ObjectId,
        "body_slot": body_ref,
        "body_entity_tag": shell.EntityTag,
        "body_tag": asdict(body_tag),
        "body_attribute_chain": body_chain,
        "seed_feature_id": seed.ObjectId,
        "seed_operation_id": operation,
        "body_progenitor_id": progenitor.ObjectId,
        "body_progenitor_secondary_id": secondary,
        "recipe_id": recipe_node.ObjectId,
        "recipe": asdict(recipe),
        "tagged_faces": tags,
        "recipe_tag_face_slots": selected_faces,
        "reference_provenance": provenance,
        "live_alias_slots": [
            {"slot": i, "canonical": v, "record": table.Records[i]}
            for i, v in enumerate(table.SlotMap)
            if i != v and table.Entities[i] is not None
        ],
        "pre_feature_closed_body_volume_mm3": shell.VolumeCm3 * 1000,
    }
    require(
        isinstance(recipe.Payload, BoundFaceRecipe) and len(recipe.Payload.Edges) == 4,
        "hole support requires complete bounded four-edge face recipe",
    )
    selected = face_ref(recipe.Payload)
    boundary = next(face for face in faces if face.FaceRef == selected)
    edges = [edge_ref(value) for value in recipe.Payload.Edges]
    require(
        len({edge["edge_slot"] for edge in edges}) == 4
        and {edge["edge_slot"] for edge in edges}
        == {use.EdgeRef for use in boundary.BoundaryUses},
        "bounded face recipe does not exhaust selected face perimeter",
    )
    normal = boundary.Surface.Normal
    norm = sqrt(dot(normal, normal))
    require(norm > 0, "selected plane normal collapsed")
    normal = [value / norm * (-1 if boundary.Reversed else 1) for value in normal]
    result["selected_face"] = {
        "face_slot": selected,
        "face_record": table.Records[selected],
        "surface_slot": StableRef(table, table.Entities[selected].Surface),
        "stored_plane_origin_mm": [value * 10 for value in boundary.Surface.OriginCm],
        "stored_plane_normal": list(boundary.Surface.Normal),
        "face_reversed": boundary.Reversed,
        "outward_normal": normal,
        "boundary_mm": [
            [value * 10 for value in ReadVertexPoint(table, use.StartVertex)]
            for use in boundary.BoundaryUses
        ],
        "recipe_boundary_edges": edges,
    }
    require(
        consumed_tag_indices == set(range(len(recipe.Tags))),
        "recipe carries unconsumed face naming operands",
    )
    result["placement_reference"] = {
        "origin_id": origin.ObjectId,
        "axis_id": axis.ObjectId,
        "origin": ObjectFields(origin.Fields["point3d"]),
        "axis_line": ObjectFields(axis.Fields["line3d"]),
        "uv": ObjectFields(origin.Fields["param"]),
        "plane_reference_axis": boundary.Surface.ReferenceAxis,
        "plane_reversed_v": boundary.Surface.ReversedV,
        "target_body_recipe_id": body_recipe_node.ObjectId,
        "target_operation_type": 33,
    }
    result["unresolved"] = [
        "complete operation field ownership and legal variant domains",
        "same-family held-out selection variants",
        "hole support frames outside the measured placement branch",
        "writer and native generated conversion acceptance",
    ]
    return result
