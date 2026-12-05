from dataclasses import fields, is_dataclass
from math import isclose, pi, sqrt

from convert.adapters.Fusion.Native.Graph.GraphValues import (
    ObjectFields,
    SeriesItems,
    MappingItems,
    PointCoords,
)
from ResolveHoleSupport import resolve_support, require, close, dot, sub, cross
from DecodeAxial import decode as decode_axial


def tree(value):
    if is_dataclass(value):
        return {field.name: tree(getattr(value, field.name)) for field in fields(value)}
    if isinstance(value, bytes):
        from hashlib import sha256

        return {"bytes": len(value), "sha256": sha256(value).hexdigest()}
    if isinstance(value, dict):
        return {str(name): tree(item) for name, item in value.items()}
    if isinstance(value, (tuple, list)):
        return [tree(item) for item in value]
    return value


def decode_hole(model, graph, native, native_geometry):
    support = resolve_support(model, graph)
    feature = graph.OneClass("DcHoleFeature")
    wanted_controls = {
        "holeType": 0,
        "HoleTapType": 0,
        "bThroughAll": False,
        "isFlipDir": False,
        "bInside1": True,
        "bInside2": True,
        "bUseFastener": False,
        "extendFaceOption": 1,
        "originRefType": 0,
        "taperDepthTol": 0.0,
    }
    require(
        all(
            type(feature.Fields[name]) is type(value) and feature.Fields[name] == value
            for name, value in wanted_controls.items()
        ),
        "unqualified simple blind flat hole control combination",
    )
    require(
        all(
            feature.Fields[name] is None
            for name in [
                "rCBDepth",
                "rCBDiameter",
                "rCSAngle",
                "rCSDiameter",
                "rThreadFeature",
                "rOriginGeomRef",
                "rRefDim1",
                "rRefDim2",
                "rRefObj1",
                "rRefObj2",
            ]
        ),
        "unqualified hole option reference",
    )
    require(
        not MappingItems(feature.Fields["origins2IDs"])
        and not SeriesItems(feature.Fields["rToEntityRefs"]),
        "unqualified extra origin or termination entity",
    )
    checks = []

    def check(name, actual, expected, exact=False):
        passed = (
            actual == expected
            if exact
            else (
                close(actual, expected)
                if isinstance(actual, (tuple, list))
                else (
                    isclose(actual, expected, rel_tol=1e-10, abs_tol=1e-6)
                    if type(actual) in (float, int) and type(expected) in (float, int)
                    else actual == expected
                )
            )
        )
        require(passed, "hole semantic/native disagreement: " + name)
        checks.append(
            {
                "field": name,
                "actual": tree(actual),
                "expected": tree(expected),
                "comparison": (
                    "exact" if exact else "geometric tolerance 1e-8 mm or scalar 1e-6"
                ),
                "equal": True,
            }
        )

    def linked(node, field, kind):
        value = graph.Resolve(node.Fields[field], node.SegmentId)
        require(
            value.ClassName == kind and value.SegmentId == feature.SegmentId,
            "unexpected hole link " + field,
        )
        return value

    def owned(node):
        require(
            linked(node, "rParentFeature", "DcHoleFeature") == feature
            and linked(node, "rParent", "DcNodes")
            == linked(feature, "rParent", "DcNodes"),
            "hole child owner differs",
        )
        require(
            node
            in [
                graph.Resolve(ref) for ref in SeriesItems(feature.Fields["childNodes"])
            ],
            "hole child absent from roster",
        )
        require(
            node.Fields["isActive"] is True and node.Fields["isEliminated"] is False,
            "inactive hole child",
        )

    parameters = []
    actual_values = {}
    component = graph.Nodes[(feature.SegmentId, support["component_id"])]
    table = (
        linked(component, "rParameters", "ParameterTable")
        if "rParameters" in component.Fields
        else graph.OneClass("ParameterTable")
    )
    require(
        linked(table, "rParent", "FusionComponent") == component,
        "parameter table component differs",
    )
    roster = [graph.Resolve(ref) for ref in SeriesItems(table.Fields["children"])]
    for field, role in [
        ("rHoleDiameter", "diameter_mm"),
        ("rHoleDepth", "hole_depth_mm"),
        ("rTipAngle", "tip_angle"),
    ]:
        binding = linked(feature, field, "DcDoubleParameter")
        owned(binding)
        require(
            linked(binding, "rrOwnerFeature", "DcHoleFeature") == feature,
            "parameter reciprocal feature owner differs",
        )
        parameter = linked(binding, "parameter", "Parameter")
        require(
            linked(parameter, "dcParameter", "DcDoubleParameter") == binding,
            "parameter binding backlink differs",
        )
        require(
            parameter in roster
            and linked(parameter, "rParent", "ParameterTable") == table,
            "model parameter table differs",
        )
        require(
            all(
                parameter.Fields[name] is False
                for name in [
                    "isUserDefined",
                    "isDriven",
                    "isExternal",
                    "isOrphan",
                    "isDirty",
                ]
            ),
            "unqualified model parameter state",
        )
        wanted = (
            native["tip_angle"] if role == "tip_angle" else native["parameters"][role]
        )
        for name, actual in [
            ("binding_value", binding.Fields["value"]),
            ("parameter_value", parameter.Fields["value"]),
            ("expression", parameter.Fields["expression"]),
            ("unit", parameter.Fields["unit"]),
            ("name", parameter.Fields["userName"]),
        ]:
            check(
                role + "/" + name,
                actual,
                wanted["value_internal"] if name.endswith("value") else wanted[name],
                exact=True,
            )
        if role == "tip_angle":
            require(
                parameter.Fields["expression"] == "180 deg"
                and parameter.Fields["unit"] == "deg"
                and binding.Fields["value"] == pi,
                "unqualified non-flat tip",
            )
            dependencies = []
            user = None
        else:
            users = [
                item
                for item in roster
                if item.ClassName == "Parameter"
                and item.Fields["userName"] == parameter.Fields["expression"]
                and item.Fields["isUserDefined"] is True
            ]
            require(
                len(users) == 1, "live driving expression does not resolve uniquely"
            )
            user = users[0]
            require(
                linked(user, "rParent", "ParameterTable") == table
                and user.Fields["dcParameter"] is None
                and user.Fields["unit"] == parameter.Fields["unit"],
                "user parameter owner/unit differs",
            )
            check(
                role + "/user_value",
                user.Fields["value"],
                wanted["value_internal"],
                exact=True,
            )
            pieces = user.Fields["expression"].split()
            require(
                len(pieces) == 2
                and pieces[1] == "mm"
                and isclose(
                    float(pieces[0]) * 0.1,
                    user.Fields["value"],
                    rel_tol=1e-14,
                    abs_tol=0,
                ),
                "unqualified literal driving expression",
            )
            dependencies = [user.Fields["userName"]]
        check(role + "/dependencies", dependencies, wanted["dependencies"], exact=True)
        actual_values[role] = binding.Fields["value"]
        parameters.append(
            {
                "field": field,
                "role": role,
                "binding_id": binding.ObjectId,
                "model_parameter_id": parameter.ObjectId,
                "user_parameter_id": user.ObjectId if user else None,
                "stored_internal_value": binding.Fields["value"],
                "stored_expression": parameter.Fields["expression"],
                "stored_unit": parameter.Fields["unit"],
                "dependencies": dependencies,
                "source_fields": {
                    "binding": tree(binding.Fields),
                    "parameter": tree(parameter.Fields),
                    "user": tree(user.Fields) if user else None,
                },
            }
        )
    tool = linked(feature, "rHoleToolBody", "DcHoleToolBody")
    owned(tool)
    require(
        linked(tool, "rHoleFeature", "DcHoleFeature") == feature,
        "tool feature backlink differs",
    )
    origin_node = graph.Nodes[
        (feature.SegmentId, support["placement_reference"]["origin_id"])
    ]
    axis_node = graph.Nodes[
        (feature.SegmentId, support["placement_reference"]["axis_id"])
    ]
    target_model = graph.Resolve(SeriesItems(feature.Fields["targetDataRefs"])[0])
    target_body = graph.Resolve(SeriesItems(target_model.Fields["dataRefs"])[0])
    origin_brep = graph.Resolve(SeriesItems(origin_node.Fields["dataRefs"])[0])
    axis_brep = graph.Resolve(SeriesItems(axis_node.Fields["dataRefs"])[0])
    expected_children = {
        origin_node.ObjectId,
        axis_node.ObjectId,
        target_model.ObjectId,
        target_body.ObjectId,
        origin_brep.ObjectId,
        axis_brep.ObjectId,
        tool.ObjectId,
        *(row["binding_id"] for row in parameters),
    }
    children = [graph.Resolve(ref) for ref in SeriesItems(feature.Fields["childNodes"])]
    require(
        len(children) == len(expected_children)
        and {node.ObjectId for node in children} == expected_children,
        "hole child roster contains unqualified additional or duplicate nodes",
    )
    dynamic = linked(tool, "rDynamicUpdateData", "DynamicUpdateData")
    require(
        linked(dynamic, "rOwnerNode", "DcHoleToolBody") == tool
        and dynamic.Fields["isBodyOK"] is True
        and dynamic.Fields["isPredecessorOK"] is True,
        "tool update ownership/health differs",
    )
    predecessor_rows = []
    predecessors = MappingItems(dynamic.Fields["predecessors"])
    wanted_predecessors = {
        support["placement_reference"]["origin_id"],
        support["placement_reference"]["axis_id"],
        *(row["binding_id"] for row in parameters),
    }
    require(
        len(predecessors) == len(wanted_predecessors), "tool predecessor count differs"
    )
    for pair in predecessors:
        node = graph.Resolve(pair.First)
        require(node.ObjectId in wanted_predecessors, "unqualified tool predecessor")
        update = linked(node, "rDynamicUpdateData", "DynamicUpdateData")
        require(
            graph.Resolve(update.Fields["rOwnerNode"]) == node
            and pair.Second == update.Fields["timeStamp"],
            "tool predecessor stamp does not bind current input",
        )
        predecessor_rows.append(
            {
                "object_id": node.ObjectId,
                "class": node.ClassName,
                "stored_stamp": pair.Second,
                "input_update_id": update.ObjectId,
            }
        )
    require(
        {row["object_id"] for row in predecessor_rows} == wanted_predecessors,
        "tool predecessor ownership differs",
    )
    pose = support["placement_reference"]
    origin = tuple(pose["origin"][key] * 10 for key in ("x", "y", "z"))
    axis_point = tuple(
        value * 10 for value in PointCoords(pose["axis_line"]["pointOnLine"])
    )
    axis = PointCoords(pose["axis_line"]["parametricDirection"])
    plane = support["selected_face"]
    normal = plane["stored_plane_normal"]
    u = pose["plane_reference_axis"]
    v = cross(normal, u)
    require(
        close(u, (1, 0, 0))
        and close(normal, (0, 0, 1))
        and pose["plane_reversed_v"] is False
        and plane["face_reversed"] is False,
        "unqualified rotated or reversed hole support frame",
    )
    uv = pose["uv"]
    reconstructed = tuple(
        plane["stored_plane_origin_mm"][i] + 10 * (u[i] * uv["x"] + v[i] * uv["y"])
        for i in range(3)
    )
    require(
        close(origin, reconstructed)
        and close(axis_point, reconstructed)
        and close(axis, plane["outward_normal"]),
        "point/axis/support frame composition differs",
    )
    check("position_mm", origin, native["position_mm"])
    require(
        native["default_direction"] is True
        and native["parametric"] is True
        and native["extent_type"] == "DistanceExtentDefinition",
        "native hole mode outside measured branch",
    )
    check("hole_type", feature.Fields["holeType"], native["hole_type"], exact=True)
    check("tap_type", feature.Fields["HoleTapType"], native["tap_type"], exact=True)
    history = next(
        body.History
        for body in model.Bodies
        if body.PartName == support["history_part"]
    )
    require(
        history.Stream.CurrentStateId == support["end_state"],
        "hole is not the final owned state",
    )
    geometry = decode_axial(history)
    cylinders = [
        face
        for face in geometry["topology"].values()
        if face["surface_type"] == "ConeNode"
    ]
    require(
        len(cylinders) == 1 and cylinders[0]["reversed"] is True,
        "hole requires one inward cylindrical cavity",
    )
    circles = [loop["uses"][0] for loop in cylinders[0]["loops"]]
    centers = [tuple(x * 10 for x in circle["center_cm"]) for circle in circles]
    require(
        all(
            isclose(
                circle["radius_cm"] * 2, actual_values["diameter_mm"], rel_tol=1e-12
            )
            for circle in circles
        ),
        "live diameter disagrees with actual hole cylinder",
    )
    mouth = [point for point in centers if close(point, origin)]
    require(
        len(mouth) == 1 and len(centers) == 2,
        "cylinder does not begin at selected support point",
    )
    end = next(point for point in centers if not close(point, origin))
    physical_direction = tuple(
        x / (actual_values["hole_depth_mm"] * 10) for x in sub(end, origin)
    )
    require(
        close(physical_direction, tuple(-x for x in axis))
        and close(physical_direction, tuple(-x for x in plane["outward_normal"])),
        "measured cavity does not extend inward from selected support",
    )
    check("physical_direction", physical_direction, native["direction"])
    removed_volume = (
        pi
        * (actual_values["diameter_mm"] * 5) ** 2
        * (actual_values["hole_depth_mm"] * 10)
    )
    require(
        isclose(
            support["pre_feature_closed_body_volume_mm3"] - geometry["volume_mm3"],
            removed_volume,
            rel_tol=1e-10,
            abs_tol=1e-6,
        ),
        "source body and current cylinder do not prove bounded subtractive operation",
    )
    observation = native_geometry["native_observation"]
    comparisons = {
        "body_count": observation["native_final_body_count"],
        "volume_mm3": observation["native_final_volume_mm3"],
        "center_mm": observation["native_final_center_mm"],
        "bounds_mm": observation["native_final_bounds_mm"],
        "surface_area_mm2": native_geometry["native_surface_area_mm2"],
        **{
            name: observation["native_final_bodies"][0][name]
            for name in ["vertices", "edges", "faces"]
        },
    }
    from DecodeAxial import near

    for name, value in comparisons.items():
        require(
            near(geometry[name], value), "independent native geometry differs: " + name
        )
        checks.append(
            {
                "field": "geometry/" + name,
                "actual": tree(geometry[name]),
                "expected": value,
                "comparison": "unchanged axial proof tolerance 1e-6/1e-9",
                "equal": True,
            }
        )
    opaque = [
        {
            "segment": segment.Metadata.Header.SegmentId,
            "record_id": record.ObjectId,
            "class_guid": group.ClassGuid,
            **tree(group.Opaque),
        }
        for segment in model.Segments
        for record in segment.Records
        for group in record.Groups
        if group.Opaque is not None
    ]
    return tree(
        {
            "support": support,
            "controls": wanted_controls,
            "native_feature_field_inventory": sorted(feature.Fields),
            "fully_projected_native_feature": False,
            "child_roster_ids": sorted(expected_children),
            "parameter_chains": parameters,
            "tool_predecessors": predecessor_rows,
            "position_mm": origin,
            "uv_reconstructed_position_mm": reconstructed,
            "stored_support_axis": axis,
            "physical_cut_direction": physical_direction,
            "cavity_end_mm": end,
            "bounded_operation": "subtractive cylinder; not extrude feature substitution",
            "removed_volume_mm3": removed_volume,
            "geometry": geometry,
            "checks": checks,
            "opaque_spans": opaque,
            "mass_cache_used": False,
            "authoring_ledger_used": False,
            "completed_features": 0,
            "strict_decode_qualified": False,
            "unresolved": [
                "isFlipDir/default-direction semantics outside measured inward branch",
                "bInside1/bInside2 and extendFaceOption variants",
                "through-all, non-flat tip, countersink/counterbore, threaded and multi-position holes",
                "arbitrary support frames and occurrences",
                "same-family held-out feature acceptance and generative native conversion",
                "all retained opaque spans and unprojected record fields",
            ],
        }
    )
