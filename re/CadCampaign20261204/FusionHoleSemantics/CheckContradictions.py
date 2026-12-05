from dataclasses import replace

from convert.adapters.Fusion.Native.Graph.GraphValues import (
    SeriesItems,
    MappingItems,
    ObjectFields,
)
from convert.Formats.Fusion.EntityCodec.Model.ValueSeries import ValueSeries
from DecodeHole import decode_hole
from ResolveHoleSupport import require


def replace_field(graph, node, name, value):
    require(name in node.Fields, "contradiction field missing")
    updated = replace(
        node,
        Groups=tuple(
            replace(
                group,
                Fields=tuple(
                    replace(field, Value=value) if field.FieldName == name else field
                    for field in group.Fields
                ),
            )
            for group in node.Groups
        ),
    )
    nodes = dict(graph.Nodes)
    nodes[(node.SegmentId, node.ObjectId)] = updated
    return replace(graph, Nodes=nodes)


def check_contradictions(model, graph, native, native_geometry):
    feature = graph.OneClass("DcHoleFeature")
    origin = graph.Resolve(SeriesItems(feature.Fields["rDRMultipleOrigins"])[0])
    axis = graph.Resolve(feature.Fields["rDRNormal"])
    brep = graph.Resolve(SeriesItems(origin.Fields["dataRefs"])[0])
    target = graph.Resolve(
        SeriesItems(
            graph.Resolve(SeriesItems(feature.Fields["targetDataRefs"])[0]).Fields[
                "dataRefs"
            ]
        )[0]
    )
    recipe_node = graph.Resolve(brep.Fields["rRecipe"])
    optional = recipe_node.Fields["m_Recipe"]
    recipe = optional.Value
    body = graph.Resolve(SeriesItems(brep.Fields["refBodies"])[0])
    diameter = graph.Resolve(feature.Fields["rHoleDiameter"])
    parameter = graph.Resolve(diameter.Fields["parameter"])
    user = next(
        node
        for node in graph.Nodes.values()
        if node.SegmentId == 0
        and node.ClassName == "Parameter"
        and node.Fields["userName"] == parameter.Fields["expression"]
    )
    tool = graph.Resolve(feature.Fields["rHoleToolBody"])
    update = graph.Resolve(tool.Fields["rDynamicUpdateData"])
    pairs = MappingItems(update.Fields["predecessors"])
    scope = brep.Fields["rScope"]
    scope_value = scope.Value
    scenarios = [
        (
            "post_feature_as_input",
            replace_field(graph, feature, "startModelHS", feature.Fields["endModelHS"]),
        ),
        (
            "foreign_body_identity",
            replace_field(graph, body, "bodyUuid", "foreign-body"),
        ),
        (
            "foreign_origin_owner",
            replace_field(
                graph, origin, "rParentFeature", target.Fields["refBodies"].Items[0]
            ),
        ),
        (
            "foreign_body_recipe",
            replace_field(
                graph, graph.Resolve(target.Fields["rRecipe"]), "m_Recipe", optional
            ),
        ),
        (
            "changed_selected_operation",
            replace_field(
                graph,
                recipe_node,
                "m_Recipe",
                replace(
                    optional,
                    Value=replace(
                        recipe,
                        Tags=tuple(
                            tuple(
                                replace(tag, OperationIds=(2147483647,))
                                for tag in group
                            )
                            for group in recipe.Tags
                        ),
                    ),
                ),
            ),
        ),
        (
            "lightweight_selection",
            replace_field(
                graph,
                recipe_node,
                "m_Recipe",
                replace(optional, Value=replace(recipe, LwdTags=recipe.Tags)),
            ),
        ),
        (
            "duplicate_perimeter",
            replace_field(
                graph,
                recipe_node,
                "m_Recipe",
                replace(
                    optional,
                    Value=replace(
                        recipe,
                        Payload=replace(
                            recipe.Payload, Edges=(recipe.Payload.Edges[0],) * 4
                        ),
                    ),
                ),
            ),
        ),
        (
            "duplicate_origin",
            replace_field(
                graph,
                feature,
                "rDRMultipleOrigins",
                ValueSeries(
                    (SeriesItems(feature.Fields["rDRMultipleOrigins"])[0],) * 2
                ),
            ),
        ),
        (
            "axis_uv_differs",
            replace_field(
                graph,
                axis,
                "param",
                replace(
                    axis.Fields["param"],
                    Fields=tuple(
                        (
                            replace(field, Value=field.Value + 0.125)
                            if field.FieldName == "x"
                            else field
                        )
                        for field in axis.Fields["param"].Fields
                    ),
                ),
            ),
        ),
        (
            "foreign_component_scope",
            replace_field(
                graph,
                brep,
                "rScope",
                replace(
                    scope,
                    Value=replace(
                        scope_value,
                        Groups=tuple(
                            replace(
                                group,
                                Fields=tuple(
                                    (
                                        replace(field, Value="foreign-component")
                                        if field.FieldName == "scopeEntityIdentifier"
                                        else field
                                    )
                                    for field in group.Fields
                                ),
                            )
                            for group in scope_value.Groups
                        ),
                    ),
                ),
            ),
        ),
        (
            "binding_value_changed",
            replace_field(graph, diameter, "value", diameter.Fields["value"] + 0.125),
        ),
        (
            "model_value_changed",
            replace_field(graph, parameter, "value", parameter.Fields["value"] + 0.125),
        ),
        (
            "user_value_changed",
            replace_field(graph, user, "value", user.Fields["value"] + 0.125),
        ),
        (
            "foreign_parameter_backlink",
            replace_field(
                graph, parameter, "dcParameter", feature.Fields["rHoleDepth"]
            ),
        ),
        (
            "unresolved_expression",
            replace_field(graph, parameter, "expression", "diameter_mm + 1 mm"),
        ),
        (
            "stale_predecessor_stamp",
            replace_field(
                graph,
                update,
                "predecessors",
                replace(
                    update.Fields["predecessors"],
                    Entries=(replace(pairs[0], Second=pairs[0].Second + 1), *pairs[1:]),
                ),
            ),
        ),
        ("unsupported_flip", replace_field(graph, feature, "isFlipDir", True)),
        ("unsupported_inside_mode", replace_field(graph, feature, "bInside1", False)),
        ("unsupported_through_all", replace_field(graph, feature, "bThroughAll", True)),
        ("unsupported_counterbore", replace_field(graph, feature, "holeType", 1)),
    ]
    scenarios.append(
        (
            "duplicate_feature_child",
            replace_field(
                graph,
                feature,
                "childNodes",
                ValueSeries(
                    (
                        *SeriesItems(feature.Fields["childNodes"]),
                        SeriesItems(feature.Fields["childNodes"])[0],
                    )
                ),
            ),
        )
    )
    rows = []
    for name, bad_graph in scenarios:
        try:
            decode_hole(model, bad_graph, native, native_geometry)
        except ValueError as error:
            rows.append({"case": name, "refused": True, "reason": str(error)})
        else:
            raise ValueError("contradictory parsed native graph accepted: " + name)
    return rows
