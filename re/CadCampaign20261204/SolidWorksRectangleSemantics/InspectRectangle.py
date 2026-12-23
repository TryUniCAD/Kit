from math import fsum
import struct

from convert import open_document
from convert.adapters.solidworks.Core.Adapter import NativePartModel
from convert.adapters.solidworks.Container.Container import SldprtArchive
from RankConstraints import rank_constraints


def inspect(content, native, modules):
    from SharedCutVerifier import equal, native_frame, digest, require

    def coords(value):
        return [getattr(value, a) for a in ["x", "y", "z"]]

    def local(entity, point):
        return (
            entity.geometry.point
            if type(entity.geometry).__name__ == "PointGeometry"
            else getattr(entity.geometry, point)
        )

    full = open_document(
        content,
        source_format="solidworks.sldprt",
        strict=True,
        include_brep=True,
        include_tessellation=False,
    )
    design = open_document(
        content,
        source_format="solidworks.sldprt",
        strict=True,
        include_brep=False,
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
        full.to_json(indent=None) == repeated.to_json(indent=None),
        "full standalone sketch repeat differs",
    )
    archive = SldprtArchive.from_bytes(content)
    model = NativePartModel(archive, None)
    require(
        len(model.sketches) == len(full.sketches) == 1 and not model.operations,
        "standalone sketch has unexpected operations",
    )
    parsed = model.sketches[0].rectangle
    require(
        parsed is not None
        and parsed.IsSketchOnly
        and parsed.Boss is None
        and not parsed.IsTerminalBaseBoss,
        "standalone rectangle lacks complete profile/configuration closure",
    )
    (sketch,) = full.sketches
    (api,) = native["sketches"]
    frame = next(
        p.transform for p in full.support_planes if p.id == sketch.support_plane_id
    )
    (feature,) = [
        f
        for f in full.feature_timeline
        if f.sketch_id == sketch.id and f.name == sketch.name
    ]
    checks = []

    def check(field, actual, expected, strict=False):
        checks.append(
            {
                "field": field,
                "actual": actual,
                "native_or_derived_expected": expected,
                "agreement": actual == expected if strict else equal(actual, expected),
            }
        )

    for key in ["feature_timeline", "sketches", "parameters", "support_planes"]:
        check(
            "read_modes:" + key, getattr(full, key) == getattr(design, key), True, True
        )
    check("body:count", len(full.bodies), native["body_count"], True)
    check("design_only:body_count", len(design.bodies), 0, True)
    check("body:brep_absent", full.brep is None, True, True)
    check("native:no_solid_mass", native["volume_mm3"], None, True)
    check("sketch:active", sketch.suppressed, False, True)
    native_axes = native_frame(api)
    for key in ["origin", "x_axis", "y_axis", "z_axis"]:
        check("frame:" + key, coords(getattr(frame, key)), native_axes[key])
    check("units:neutral_mm", full.units.value, "mm", True)
    display = (
        model.linear_display.UnitName if model.linear_display is not None else None
    )
    if display is not None:
        check(
            "units:source_display",
            display,
            {5: "mm", 3: "in"}[native["units_code"]],
            True,
        )
    entities = {e.id: e for e in sketch.entities}
    lines = [e for e in sketch.entities if not e.construction]
    require(
        len(lines) == 4
        and all(type(e.geometry).__name__ == "LineGeometry" for e in lines),
        "standalone rectangle must have four actual lines",
    )
    native_segments = [
        e for e in api["entities"] if e["type"] == 0 and not e["construction"]
    ]
    check("geometry:line_count", len(lines), len(native_segments), True)

    def world(point):
        return [
            frame.origin.__getattribute__(axis)
            + point.x * frame.x_axis.__getattribute__(axis)
            + point.y * frame.y_axis.__getattribute__(axis)
            for axis in ["x", "y", "z"]
        ]

    for line in lines:
        (source,) = [
            e
            for e in native_segments
            if e["id"][0] == line.attributes["native_segment_id"]
        ]
        first, second = world(line.geometry.start), world(line.geometry.end)
        check(
            "line:" + str(source["id"][0]) + ":world_endpoints",
            (
                equal(first, source["start_world_mm"])
                and equal(second, source["end_world_mm"])
            )
            or (
                equal(first, source["end_world_mm"])
                and equal(second, source["start_world_mm"])
            ),
            True,
            True,
        )
    owners = []
    for parameter in full.parameters:
        (measured,) = [
            d
            for f in native["feature_tree"]
            if f["name"] == feature.name
            for d in f["dimensions"]
            if d["name"] == parameter.name
        ]
        require(
            parameter.provenance is not None, "standalone dimension lacks source owner"
        )
        (span,) = [
            s for s in parameter.provenance.spans if s.record_kind == "dimension-scalar"
        ]
        wire = struct.unpack_from("<d", archive.require(span.stream), span.offset)[0]
        check(
            "dimension:" + parameter.name + ":SI_owner",
            wire,
            measured["system_value"],
            True,
        )
        check(
            "dimension:" + parameter.name + ":public_native_SI",
            parameter.attributes["native_value"],
            wire,
            True,
        )
        check("dimension:" + parameter.name + ":mm", parameter.value.value, wire * 1000)
        check(
            "dimension:" + parameter.name + ":owner",
            parameter.owner_id,
            feature.id,
            True,
        )
        check(
            "dimension:" + parameter.name + ":driving",
            parameter.role.value,
            "driving",
            True,
        )
        check(
            "dimension:" + parameter.name + ":membership",
            parameter.id in feature.parameter_ids
            and parameter.id in sketch.parameter_ids,
            True,
            True,
        )
        owners.append(
            {
                "name": parameter.name,
                "owner_id": parameter.owner_id,
                "parameter_id": parameter.id,
                "stream": span.stream,
                "scalar_offset": span.offset,
                "wire_metres": wire,
                "public_mm": parameter.value.value,
            }
        )
    require(
        len(owners) == 2 and len({o["scalar_offset"] for o in owners}) == 2,
        "standalone dimensions are not distinct",
    )
    native_rules = [
        r for r in sketch.constraints if r.attributes.get("inferred") is not True
    ]
    check("constraints:native_count", len(native_rules), len(api["relations"]), True)
    matched = []
    rules = []
    for rule in native_rules:
        code = rule.attributes["native_code"]
        operands = []
        if code in (4, 5):
            segment = rule.attributes["native_segment_id"]
            matches = [
                (i, r)
                for i, r in enumerate(api["relations"])
                if r["type"] == code and r["entities"][0]["id"][0] == segment
            ]
            require(
                len(rule.references) == 1
                and entities[rule.references[0].entity_id].attributes[
                    "native_segment_id"
                ]
                == segment,
                "axis constraint operand does not own its actual line",
            )
        else:
            ids = rule.attributes["native_point_ids"]
            matches = [
                (i, r)
                for i, r in enumerate(api["relations"])
                if r["type"] == code
                and tuple(tuple(e["id"]) for e in r["entities"]) == ids
            ]
        require(
            len(matches) == 1,
            "native rule type and actual ordered operands are ambiguous",
        )
        index, measured = matches[0]
        matched.append(index)
        check("constraint:" + rule.id + ":driving", rule.driving, True, True)
        check("constraint:" + rule.id + ":active", rule.suppressed, False, True)
        if code in (1, 9):
            require(
                len(rule.references) == len(measured["entities"]) == 2,
                "native point operand count differs",
            )
            for i, (reference, observation) in enumerate(
                zip(rule.references, measured["entities"], strict=True)
            ):
                point = local(entities[reference.entity_id], reference.point)
                check(
                    "constraint:" + rule.id + ":point_" + str(i),
                    [point.x, point.y],
                    observation["point_local_mm"][:2],
                )
                operands.append(
                    {
                        "entity_id": reference.entity_id,
                        "point": reference.point,
                        "native_point_id": observation["id"],
                        "local_mm": [point.x, point.y],
                    }
                )
        require(
            rule.provenance is not None
            and all(s.length > 0 for s in rule.provenance.spans),
            "native rule lacks real record provenance",
        )
        rules.append(
            {
                "id": rule.id,
                "code": code,
                "native_relation_index": index,
                "operands": operands,
                "parameter_id": rule.parameter_id,
                "source_spans": [
                    {
                        "stream": s.stream,
                        "offset": s.offset,
                        "length": s.length,
                        "kind": s.record_kind,
                    }
                    for s in rule.provenance.spans
                ],
            }
        )
    check(
        "constraints:complete_native_bijection",
        len(set(matched)) == len(matched) == 7,
        True,
        True,
    )
    (loop,) = sketch.closed_profile_entity_ids
    points = [entities[i].geometry.start for i in loop]
    products = [
        p.x * points[(i + 1) % 4].y - p.y * points[(i + 1) % 4].x
        for i, p in enumerate(points)
    ]
    area = fsum(products) / 2
    require(area > 0, "rectangle perimeter is not positive and closed")
    center = [
        fsum(
            (getattr(points[i], axis) + getattr(points[(i + 1) % 4], axis))
            * products[i]
            for i in range(4)
        )
        / (6 * area)
        for axis in ["x", "y"]
    ]
    center_world = [
        coords(frame.origin)[i]
        + center[0] * coords(frame.x_axis)[i]
        + center[1] * coords(frame.y_axis)[i]
        for i in range(3)
    ]
    check("section:area_mm2", area, api["section_area_mm2"])
    check("section:center_world_mm", center_world, api["section_center_world_mm"])
    rank = rank_constraints(sketch)
    check(
        "constraints:fully_defined_from_actual_rank",
        rank["free_local_coordinates"] == 0,
        api["fully_defined"],
        True,
    )
    return {
        "source_sha256": digest(content),
        "neutral_sha256": digest(full.to_json(indent=None).encode()),
        "repeat_decode_identical": True,
        "checks": checks,
        "standalone_closed_profile": True,
        "body_count": len(full.bodies),
        "width_height_owners": owners,
        "native_rules": rules,
        "rank_evidence": rank,
        "native_fully_defined": api["fully_defined"],
        "native_constraint_status": api["constraint_status"],
        "public_fully_defined_field": "not present; independently derived rank is research evidence only",
        "native_units_code": native["units_code"],
        "public_source_display_unit": display,
        "canonical_units": full.units.value,
        "section": {"area_mm2": area, "center_world_mm": center_world},
        "retained_native_only_features": sum(
            type(f.definition).__name__ == "NativeFeatureDefinition"
            for f in full.feature_timeline
        ),
        "unresolved": "complete native record domains and native generated-output acceptance remain unqualified",
    }
