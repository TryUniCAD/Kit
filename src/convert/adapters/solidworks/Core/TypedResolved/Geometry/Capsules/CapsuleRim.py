from math import pi as HalfTurn, tau as FullTurn

from convert.Geometry.Extrude.Trimmed.TrimOperand import TrimOperand
from interchange.geometry.Models.GeometryCurves import ArcGeometry, LineGeometry
from interchange.geometry.Models.VectorPlane import PlaneVector


# exact sketch joins prevent trigonometric rounding from moving solid vertices
def CapsuleRim(
    Points: tuple[tuple[float, float], ...], Radius: float, Start: float
) -> tuple[TrimOperand, ...]:
    First, Second, Third, Fourth, LeftCenter, RightCenter = (
        PlaneVector(*Point) for Point in Points
    )
    Right = ArcGeometry(RightCenter, Radius, Start, Start + HalfTurn)
    LeftArc = ArcGeometry(LeftCenter, Radius, Start + HalfTurn, Start + FullTurn)
    return (
        TrimOperand(LineGeometry(First, Second), First, Second),
        TrimOperand(Right, Second, Third),
        TrimOperand(LineGeometry(Third, Fourth), Third, Fourth),
        TrimOperand(LeftArc, Fourth, First),
    )
