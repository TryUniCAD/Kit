from dataclasses import replace as ReplaceValue
from typing import cast as CastValue

from convert.adapters.solidworks.Core.Preparation.Readback.ExactMm import (
    ExactMm,
    SketchMm,
)
from interchange.Core.Common import FreezeMapping
from interchange.geometry.Models.GeometryCurves import CircleGeometry
from interchange.geometry.Models.Sketch import Sketch
from interchange.geometry.Models.VectorPlane import PlaneVector
from interchange.Records.RecordParameter import Parameter


# stored metre words restore the centre and driver while regeneration still proves every other field
def ReadColdCircle(
    Original: Sketch, Drivers: tuple[Parameter, ...]
) -> tuple[Sketch, Parameter]:
    PointsValue = Original.attributes.get("native_point_metres")
    if (
        Original.attributes.get("typed_curve") != "circle"
        or type(PointsValue) is not tuple
        or len(Drivers) != 1
        or len(Original.closed_profile_entity_ids) != 1
    ):
        raise ValueError("SOLIDWORKS cold circle requires its typed centre and driver")
    (Driver,), ((CurveId,),) = Drivers, Original.closed_profile_entity_ids
    (Curve,) = (Entity for Entity in Original.entities if Entity.id == CurveId)
    Geometry = Curve.geometry
    (Radial,) = (
        Relation
        for Relation in Original.constraints
        if Relation.parameter_id == Driver.id
    )
    if (
        type(Geometry) is not CircleGeometry
        or Radial.kind not in ("radius", "diameter")
        or Driver.attributes.get("native_unit") != "m"
        or Driver.value.unit != "mm"
        or type(Driver.value.value) is not float
    ):
        raise ValueError("SOLIDWORKS cold circle requires its typed radial size")
    CentreX, CentreY = CastValue(tuple[tuple[object, object], ...], PointsValue)[0]
    Length = SketchMm(Driver.attributes.get("native_value"), Driver.value.value)
    return (
        ReplaceValue(
            Original,
            entities=(
                ReplaceValue(
                    Curve,
                    geometry=CircleGeometry(
                        PlaneVector(
                            ExactMm(CentreX, Geometry.center.x),
                            ExactMm(CentreY, Geometry.center.y),
                        ),
                        Length / 2 if Radial.kind == "diameter" else Length,
                    ),
                    attributes=FreezeMapping(),
                    provenance=None,
                ),
            ),
            constraints=tuple(
                ReplaceValue(Relation, attributes=FreezeMapping(), provenance=None)
                for Relation in Original.constraints
            ),
            attributes=FreezeMapping(),
            provenance=None,
        ),
        ReplaceValue(
            Driver,
            owner_id=Original.id,
            value=ReplaceValue(Driver.value, value=Length),
            attributes=FreezeMapping(),
            provenance=None,
        ),
    )
