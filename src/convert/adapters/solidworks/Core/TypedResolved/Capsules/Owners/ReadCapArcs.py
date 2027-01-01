from math import atan2 as AngleOf, dist as Distance, pi as HalfTurn, tau as FullTurn

from convert.adapters.solidworks.Archive.Construction.Capsules.Neutral.CheckCapsule import (
    CheckCapsule,
)
from interchange.geometry.Models.GeometryCurves import ArcGeometry
from interchange.geometry.Models.VectorPlane import PlaneVector


# the centre axis determines tangency while the first right endpoint supplies the radius in native metres
def ReadCapArcs(Points: tuple[tuple[float, float], ...]) -> tuple[float, float]:
    LeftCenter, RightCenter = Points[4:]
    Radius = Distance(Points[1], RightCenter)
    Start = AngleOf(LeftCenter[0] - RightCenter[0], RightCenter[1] - LeftCenter[1])
    Right = ArcGeometry(PlaneVector(*RightCenter), Radius, Start, Start + HalfTurn)
    LeftArc = ArcGeometry(
        PlaneVector(*LeftCenter), Radius, Start + HalfTurn, Start + FullTurn
    )
    CheckCapsule(Points, Right, LeftArc, 1.0)
    return Radius, Start
