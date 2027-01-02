# SPDX-License-Identifier: MIT
"""Project authored neutral drivers into the existing checked native family plans."""
from dataclasses import replace
from math import isfinite

from EncoderRoundTrip.Source import encode_writer_input
from convert.adapters.solidworks.Core.Preparation.Chamfers.IsChmfPart import IsChmfPart
from convert.adapters.solidworks.Core.Preparation.Chamfers.PlanChmfPart import PlanChmfPart
from convert.adapters.solidworks.Core.Preparation.Chamfers.PrepChmfPart import PrepChmfPart
from convert.adapters.solidworks.Core.Preparation.Patterns.IsPatPart import IsPatPart
from convert.adapters.solidworks.Core.Preparation.Patterns.PlanLinPattern import PlanLinPattern
from convert.adapters.solidworks.Core.Preparation.Patterns.PrepPatPart import PrepPatPart
from convert.adapters.solidworks.Core.Preparation.RequirePartPath import RequirePartPath
from convert.adapters.solidworks.Core.Preparation.Sweeps.IsSweepPart import IsSweepPart
from convert.adapters.solidworks.Core.Preparation.Sweeps.PlanSweepPart import PlanSweepPart
from convert.adapters.solidworks.Core.Preparation.Sweeps.PrepSweepPart import PrepSweepPart
from interchange.geometry.Models.GeometryCurves import ArcGeometry, CircleGeometry


def family(document):
    matches = [name for name, admits in (("chamfer", IsChmfPart), ("pattern", IsPatPart), ("sweep", IsSweepPart))
               if admits(document)]
    if len(matches) > 1:
        raise ValueError("ambiguous part composition")
    return matches[0] if matches else None


def validate(document, name, locator, epoch):
    if (document.source.format_id not in ("neutral", "kit-neutral") or document.source.attributes or document.brep_payloads
            or "kit.research_read_status" in document.metadata):
        raise ValueError("composed generation requires authored neutral intent")
    encode_writer_input(document)
    target = RequirePartPath(locator, epoch)
    if name == "chamfer":
        return PlanChmfPart(document, AllowDistancePair=True)
    if name == "sweep":
        return PlanSweepPart(document, target)
    if name == "pattern":
        return PlanLinPattern(document, target)
    raise ValueError("unsupported part composition")


def edit_owner(document, name, driver, value):
    if name == "sweep":
        sketch, = [s for s in document.sketches if s.id == driver.owner_id and s.parameter_ids == (driver.id,)]
        entity, = sketch.entities
        geometry = entity.geometry
        if type(geometry) is CircleGeometry:
            geometry = replace(geometry, radius=value.value / 2)
        elif type(geometry) is ArcGeometry:
            geometry = replace(geometry, radius=value.value, center=replace(geometry.center, y=value.value))
        else:
            raise ValueError("unsupported sweep driver")
        changed = replace(sketch, entities=(replace(entity, geometry=geometry),))
        return replace(document, sketches=tuple(changed if s.id == sketch.id else s for s in document.sketches))
    step = document.feature_timeline[-1]
    if step.id != driver.owner_id or driver.id not in step.parameter_ids:
        raise ValueError("edit must belong to the finishing feature")
    fields = {"chamfer": {"D1": "distance", "D3": "second_distance", "D2": "angle"},
              "pattern": {"D1": "instance_count", "D3": "spacing"}}
    field = fields[name].get(driver.name)
    if not field:
        raise ValueError("unsupported feature parameter")
    if field == "instance_count":
        if type(value.value) is not int or not 2 <= value.value <= 8:
            raise ValueError("pattern count requires two to eight instances")
        body, = document.bodies
        if body.topology.solid_count == 1:
            count = value.value
            topology = replace(body.topology, face_count=6 + 5 * count, edge_count=12 + 12 * count,
                               vertex_count=8 + 8 * count)
            document = replace(document, bodies=(replace(body, topology=topology),))
    definition = replace(step.definition, **{field: value.value if field == "instance_count" else value})
    return replace(document, feature_timeline=(*document.feature_timeline[:-1], replace(step, definition=definition)))


def prepare(document, name, edit, locator, epoch):
    validate(document, name, locator, epoch)
    if edit is None:
        return document
    if not isinstance(edit, dict) or set(edit) != {"parameter_id", "value", "unit"}:
        raise ValueError("expected an absolute parameter edit with explicit units")
    driver, = [p for p in document.parameters if p.id == edit["parameter_id"]]
    amount = edit["value"]
    if (type(amount) not in (int, float) or not isfinite(amount) or amount <= 0
            or driver.value.unit != edit["unit"] or amount == driver.value.value):
        raise ValueError("invalid or unchanged feature driver")
    value = replace(driver.value, value=amount)
    updated = edit_owner(document, name, driver, value)
    updated = replace(updated, parameters=tuple(replace(p, value=value) if p.id == driver.id else p
                                                for p in document.parameters))
    validate(updated, name, locator, epoch)
    return updated


def emit(document, name, locator, epoch):
    validate(document, name, locator, epoch)
    builder = {"chamfer": PrepChmfPart, "pattern": PrepPatPart, "sweep": PrepSweepPart}[name]
    options = {"AllowDistancePair": True} if name == "chamfer" else {}
    return builder(document, locator, epoch, **options).BytesValue
