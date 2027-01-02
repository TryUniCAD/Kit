from typing import cast as CastValue

from convert.adapters.solidworks.Archive.Construction.Capsules.Neutral.CheckCapsule import (
    CheckCapsule,
)
from convert.adapters.solidworks.Archive.Construction.Capsules.Neutral.ReadCapArcs import (
    ReadCapArcs,
)
from convert.adapters.solidworks.Archive.Construction.Styles.ReadStyleNum import (
    ReadStyleNum,
)
from interchange.Enums.EnumGeometry import GeometryKind
from interchange.geometry.Models.GeometryCurves import ArcGeometry, LineGeometry
from interchange.geometry.Models.Sketch import Sketch
from interchange.geometry.Models.VectorPlane import PlaneVector


# each line owns two boundary points and each arc supplies a distinct centre so no point needs fitting
def ReadCapsule(Profile: Sketch, ScaleValue: float) -> tuple[tuple[float, float], ...]:
    Order = tuple(Entity.id for Entity in Profile.entities)
    if (
        Profile.suppressed is not False
        or Profile.constraints
        or Profile.parameter_ids
        or Profile.attributes
        or len(Order) != 4
        or len(set(Order)) != 4
        or Profile.closed_profile_entity_ids != (Order,)
        or any(
            Entity.construction is not False
            or Entity.fixed is not False
            or Entity.attributes
            for Entity in Profile.entities
        )
    ):
        raise ValueError(
            "capsule requires a single ordered unconstrained four segment profile"
        )
    Lower, Right, Upper, LeftEnd = Profile.entities
    Bottom = Lower.geometry
    RightArc = Right.geometry
    TopLine = Upper.geometry
    LeftArc = LeftEnd.geometry
    if (
        Lower.kind != GeometryKind.KLine
        or Upper.kind != GeometryKind.KLine
        or Right.kind != GeometryKind.KArcGeometry
        or LeftEnd.kind != GeometryKind.KArcGeometry
        or type(Bottom) is not LineGeometry
        or type(TopLine) is not LineGeometry
        or type(RightArc) is not ArcGeometry
        or type(LeftArc) is not ArcGeometry
    ):
        raise ValueError("capsule requires alternating lines and circular arcs")
    Points: list[tuple[float, float]] = []
    for Point in (
        Bottom.start,
        Bottom.end,
        TopLine.start,
        TopLine.end,
        LeftArc.center,
        RightArc.center,
    ):
        if type(CastValue(object, Point)) is not PlaneVector:
            raise ValueError("capsule points must be planar")
        Points.append(
            (
                ReadStyleNum(Point.x, "capsule x coordinate") * ScaleValue,
                ReadStyleNum(Point.y, "capsule y coordinate") * ScaleValue,
            )
        )
    Values = tuple(Points)
    CheckCapsule(Values, RightArc, LeftArc, ScaleValue)
    _ = ReadCapArcs(Values)
    return Values
