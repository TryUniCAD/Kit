from dataclasses import replace as ReplaceValue
from math import hypot as HypotValue

from convert.adapters.solidworks.Core.TypedResolved.Curves.TypedCurve import TypedCurve
from convert.adapters.solidworks.Core.TypedResolved.TypedProvenance import (
    TypedProvenance,
)
from interchange.Core.Common import FreezeMapping
from interchange.geometry.Models.GeometryConics import EllipseGeometry
from interchange.geometry.Models.GeometryCurves import CircleGeometry
from interchange.geometry.Models.VectorPlane import PlaneVector
from interchange.geometry.Models.Sketch import ConstraintRef, Sketch, SketchRelation


# the typed table proves the closed profile and centre relation that byte markers cannot show
def CurveSketch(SketchValue: Sketch, CurveValue: TypedCurve) -> Sketch:
    Curves = tuple(
        Entity
        for Entity in SketchValue.entities
        if str(Entity.kind) == CurveValue.KindValue and not Entity.construction
    )
    if len(Curves) != 1:
        return SketchValue
    (Curve,) = Curves
    Centre = PlaneVector(*(Metres / 0.001 for Metres in CurveValue.PointsValue[0]))
    Geometry = Curve.geometry
    if (
        not isinstance(Geometry, (CircleGeometry, EllipseGeometry))
        or HypotValue(Geometry.center.x - Centre.x, Geometry.center.y - Centre.y) > 1e-6
    ):
        return SketchValue
    Relations = SketchValue.constraints
    if CurveValue.IsFixed:
        Relations = (
            *Relations,
            SketchRelation(
                f"{SketchValue.id}:fixed-centre",
                "fixed",
                (ConstraintRef(Curve.id, "center"),),
                provenance=TypedProvenance(CurveValue.OwnerValue, SketchValue.id),
            ),
        )
    return ReplaceValue(
        SketchValue,
        entities=tuple(
            (
                ReplaceValue(Entity, geometry=ReplaceValue(Geometry, center=Centre))
                if Entity is Curve
                else Entity
            )
            for Entity in SketchValue.entities
        ),
        constraints=Relations,
        closed_profile_entity_ids=((Curve.id,),),
        attributes=FreezeMapping(
            {
                **SketchValue.attributes,
                "typed_curve": CurveValue.KindValue,
                "native_point_metres": CurveValue.PointsValue,
            }
        ),
    )
