from dataclasses import replace as ReplaceValue
from math import atan2 as ArcTangent, hypot as HypotValue

from convert.adapters.solidworks.Core.TypedResolved.Curves.TypedArc import TypedArc
from convert.adapters.solidworks.Core.TypedResolved.TypedProvenance import (
    TypedProvenance,
)
from interchange.Core.Common import FreezeMapping
from interchange.geometry.Models.GeometryCurves import ArcGeometry, CircleGeometry
from interchange.geometry.Models.Sketch import ConstraintRef, Sketch, SketchRelation
from interchange.geometry.Models.VectorPlane import PlaneVector


# the stored table has one arc so the full circle guessed from its radius is the same entity
def ArcSketch(SketchValue: Sketch, ArcValue: TypedArc) -> Sketch:
    Centre, Start, Finish = (
        PlaneVector(*(Metres / 0.001 for Metres in PointValue))
        for PointValue in ArcValue.PointsValue
    )
    Radius = HypotValue(Start.x - Centre.x, Start.y - Centre.y)
    ArcEntities = tuple(
        Entity
        for Entity in SketchValue.entities
        if isinstance(Entity.geometry, ArcGeometry) and not Entity.construction
    )
    if len(ArcEntities) != 1 or any(
        not isinstance(Entity.geometry, (ArcGeometry, CircleGeometry))
        or HypotValue(
            Entity.geometry.center.x - Centre.x, Entity.geometry.center.y - Centre.y
        )
        > 1e-6
        or abs(Entity.geometry.radius - Radius) > 1e-6
        for Entity in SketchValue.entities
    ):
        return SketchValue
    (ArcEntity,) = ArcEntities
    return ReplaceValue(
        SketchValue,
        entities=(
            ReplaceValue(
                ArcEntity,
                geometry=ArcGeometry(
                    Centre,
                    Radius,
                    ArcTangent(Start.y - Centre.y, Start.x - Centre.x),
                    ArcTangent(Finish.y - Centre.y, Finish.x - Centre.x),
                ),
            ),
        ),
        constraints=(
            *(
                ReplaceValue(
                    Relation,
                    references=tuple(
                        ConstraintRef(ArcEntity.id, Reference.point)
                        for Reference in Relation.references
                    ),
                )
                for Relation in SketchValue.constraints
            ),
            *(
                SketchRelation(
                    f"{SketchValue.id}:arc-relation:{Index}",
                    KindValue,
                    tuple(
                        ConstraintRef(ArcEntity.id, RoleValue) for RoleValue in Roles
                    ),
                    provenance=TypedProvenance(ArcValue.OwnerValue, SketchValue.id),
                )
                for Index, (KindValue, Roles) in enumerate(ArcValue.RelationsValue)
            ),
        ),
        closed_profile_entity_ids=(),
        attributes=FreezeMapping(
            {
                **SketchValue.attributes,
                "typed_curve": "arc",
                "native_point_metres": ArcValue.PointsValue,
            }
        ),
    )
