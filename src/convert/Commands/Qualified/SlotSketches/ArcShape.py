from math import (
    dist as Distance,
    isfinite as IsFinite,
    pi as HalfTurn,
    sqrt as SquareRoot,
    ulp as UnitStep,
)

from convert.Commands.Qualified.SlotSketches.ResolveArc import ResolveArc
from convert.Commands.Qualified.SlotSketches.SlotDesigns import (
    CenterArcSlot,
    ThreePointSlot,
)
from convert.Geometry.Extrude.Trimmed.TrimOperand import ReadOperand
from convert.Geometry.Extrude.Trimmed.TrimOrder import JoinTolerance
from interchange.geometry.Models.GeometryCurves import ArcGeometry


# a major turn can bring outward semicircles into contact even when all four trim joins are distinct
def ArcShape(Control: CenterArcSlot | ThreePointSlot) -> tuple[ArcGeometry, ...]:
    Design = ResolveArc(Control)
    Center, Radius, Sweep = Design.Center, Design.Radius, Design.Sweep
    HalfWidth = Design.Width / 2
    if not 0 < HalfWidth < Radius or not IsFinite(Radius + HalfWidth):
        raise ValueError(
            "arc slot width must be positive and smaller than the diameter"
        )
    Start = Design.StartAngle
    Finish = Start + Sweep
    Lower, Upper = min(Start, Finish), max(Start, Finish)
    AxisCurve = ArcGeometry(Center, Radius, Lower, Upper)
    AxisPart = ReadOperand(AxisCurve)
    First, LastPoint = AxisPart.Start, AxisPart.Finish
    if isinstance(Control, ThreePointSlot):
        First, LastPoint = (
            (Control.Start, Control.Finish)
            if Sweep > 0
            else (Control.Finish, Control.Start)
        )
    Chord = Distance((First.x, First.y), (LastPoint.x, LastPoint.y))
    Tolerance = JoinTolerance((AxisPart,))
    Scale = max(abs(Center.x), abs(Center.y)) + Radius + HalfWidth
    Limit = min(HalfWidth, Radius - HalfWidth, Chord)
    if (
        not IsFinite(Scale)
        or not IsFinite(Chord)
        or Limit <= Tolerance
        or 4 * UnitStep(Scale) > Limit * SquareRoot(UnitStep(1.0))
    ):
        raise ValueError(
            "arc slot dimensions must remain distinct at the requested placement"
        )
    if abs(Sweep) > HalfTurn and Chord - Design.Width <= Tolerance:
        raise ValueError("arc slot end caps must not touch or overlap")
    FirstCap = ArcGeometry(First, HalfWidth, Lower - HalfTurn, Lower)
    LastCap = ArcGeometry(LastPoint, HalfWidth, Upper, Upper + HalfTurn)
    return (
        AxisCurve,
        ArcGeometry(Center, Radius + HalfWidth, Lower, Upper),
        LastCap if Sweep > 0 else FirstCap,
        ArcGeometry(Center, Radius - HalfWidth, Lower, Upper),
        FirstCap if Sweep > 0 else LastCap,
    )
