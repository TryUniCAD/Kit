from math import atan2 as AngleOf, dist as Distance, pi as HalfTurn, tau as FullTurn

from convert.adapters.solidworks.Archive.Construction.Capsules.Neutral.CheckCapsule import (
    CheckCapsule,
)
from interchange.geometry.Models.GeometryCurves import ArcGeometry
from interchange.geometry.Models.VectorPlane import PlaneVector


# the longer of the centre line and the diameter retains direction when translation rounds the shorter vector
def ReadCapArcs(Points: tuple[tuple[float, float], ...]) -> tuple[float, float]:
    Second, Third = Points[1:3]
    LeftCenter, RightCenter = Points[4:]
    Radius = Distance(Second, RightCenter)
    if Distance(Second, Third) > Distance(LeftCenter, RightCenter):
        Start = AngleOf(Second[1] - Third[1], Second[0] - Third[0])
    else:
        Start = AngleOf(LeftCenter[0] - RightCenter[0], RightCenter[1] - LeftCenter[1])
    Right = ArcGeometry(PlaneVector(*RightCenter), Radius, Start, Start + HalfTurn)
    LeftArc = ArcGeometry(
        PlaneVector(*LeftCenter), Radius, Start + HalfTurn, Start + FullTurn
    )
    CheckCapsule(Points, Right, LeftArc, 1.0)
    return Radius, Start
