from dataclasses import replace as ReplaceValue
from math import pi as HalfTurn, tau as FullTurn

from convert.adapters.solidworks.Core.TypedResolved.Capsules.Owners.CapsuleOwner import (
    CapsuleOwner,
)
from convert.adapters.solidworks.Core.TypedResolved.NativeNodeId import NativeNodeId
from interchange.Core.Common import FreezeMapping
from interchange.Enums.EnumGeometry import GeometryKind
from interchange.geometry.Models.GeometryCurves import ArcGeometry, LineGeometry
from interchange.geometry.Models.Sketch import Sketch
from interchange.geometry.Models.VectorPlane import PlaneVector


# public sketch units must match the analytic solid even when the file displays metres
def CapPoints(Owner: CapsuleOwner) -> tuple[tuple[float, float], ...]:
    return tuple(
        (CoordX / 0.001, CoordY / 0.001) for CoordX, CoordY in Owner.PointValues
    )


# the native arrays group lines and arcs separately while the closed sketch follows the shared joins
def CapProfile(Profile: Sketch, Owner: CapsuleOwner) -> Sketch:
    Lower, Upper, Right, LeftEnd = Profile.entities
    Ordered = (Lower, Right, Upper, LeftEnd)
    if (
        Profile.id != f"sldprt:sketch:{NativeNodeId(Owner.BossValue.ProfileValue)}"
        or Profile.support_plane_id != f"sldprt:plane:{NativeNodeId(Owner.PlaneValue)}"
        or Profile.constraints
        or Profile.parameter_ids
        or Profile.suppressed
        or any(Entity.construction or Entity.fixed for Entity in Ordered)
        or any(Entity.kind != GeometryKind.KLine for Entity in (Lower, Upper))
        or any(Entity.kind != GeometryKind.KArcGeometry for Entity in (Right, LeftEnd))
        or any(
            Entity.attributes.get("endpoint_indices") != (Index, (Index + 1) % 4)
            for Index, Entity in enumerate(Ordered)
        )
    ):
        raise ValueError("unresolved public capsule profile")
    First, Second, Third, Fourth, LeftCenter, RightCenter = tuple(
        PlaneVector(*Point) for Point in CapPoints(Owner)
    )
    Start = Owner.StartValue
    Radius = Owner.RadiusValue / 0.001
    Shapes = (
        ReplaceValue(Lower, geometry=LineGeometry(First, Second)),
        ReplaceValue(
            Right, geometry=ArcGeometry(RightCenter, Radius, Start, Start + HalfTurn)
        ),
        ReplaceValue(Upper, geometry=LineGeometry(Third, Fourth)),
        ReplaceValue(
            LeftEnd,
            geometry=ArcGeometry(
                LeftCenter, Radius, Start + HalfTurn, Start + FullTurn
            ),
        ),
    )
    Attributes = FreezeMapping(
        {**Profile.attributes, "solidworks.capsule_points_m": Owner.PointValues}
    )
    return ReplaceValue(
        Profile,
        entities=Shapes,
        closed_profile_entity_ids=(tuple(Entity.id for Entity in Shapes),),
        attributes=Attributes,
    )
