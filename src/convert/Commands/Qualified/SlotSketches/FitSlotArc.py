from math import (
    atan2 as PolarAngle,
    dist as Distance,
    hypot as Magnitude,
    isfinite as IsFinite,
    sqrt as SquareRoot,
    tau as FullTurn,
    ulp as UnitStep,
)

from convert.Commands.Qualified.SlotSketches.SlotDesigns import CenterArcSlot
from convert.Geometry.Extrude.Trimmed.TrimOrder import KJoinFloor
from interchange.geometry.Models.VectorPlane import PlaneVector


# normalized chords prevent absolute coordinates and model units from dominating the circumcentre solve
def FitSlotArc(
    Start: PlaneVector, Through: PlaneVector, Finish: PlaneVector, Width: float
) -> CenterArcSlot:
    First = (Through.x - Start.x, Through.y - Start.y)
    Second = (Finish.x - Start.x, Finish.y - Start.y)
    Lengths = (Magnitude(*First), Magnitude(*Second), Distance(First, Second))
    Scale = max(Lengths)
    if not IsFinite(Scale) or min(Lengths) <= KJoinFloor:
        raise ValueError("arc slot requires three distinct points")
    FirstX, FirstY = First[0] / Scale, First[1] / Scale
    SecondX, SecondY = Second[0] / Scale, Second[1] / Scale
    Cross = FirstX * SecondY - FirstY * SecondX
    if abs(Cross) <= SquareRoot(UnitStep(1.0)):
        raise ValueError("arc slot points cannot reliably determine a circle")
    FirstNorm = FirstX * FirstX + FirstY * FirstY
    SecondNorm = SecondX * SecondX + SecondY * SecondY
    Center = PlaneVector(
        Start.x + Scale * ((FirstNorm * SecondY - SecondNorm * FirstY) / (2 * Cross)),
        Start.y + Scale * ((SecondNorm * FirstX - FirstNorm * SecondX) / (2 * Cross)),
    )
    Vectors = tuple(
        (Point.x - Center.x, Point.y - Center.y) for Point in (Start, Through, Finish)
    )
    Radius = Magnitude(*Vectors[0])
    Tolerance = max(KJoinFloor, 8 * UnitStep(max(abs(Center.x), abs(Center.y), Radius)))
    if not IsFinite(Radius) or any(
        abs(Magnitude(*Vector) - Radius) > Tolerance for Vector in Vectors
    ):
        raise ValueError("arc slot points must lie on one representable circle")
    StartAngle, MiddleAngle, EndAngle = (
        PolarAngle(DeltaY, DeltaX) for DeltaX, DeltaY in Vectors
    )
    Direction = 1.0 if Cross > 0 else -1.0
    SpanAngle = (Direction * (EndAngle - StartAngle)) % FullTurn
    if not 0 < (Direction * (MiddleAngle - StartAngle)) % FullTurn < SpanAngle:
        raise ValueError("arc slot through point must lie between its ends")
    return CenterArcSlot(Center, Radius, StartAngle, Direction * SpanAngle, Width)
