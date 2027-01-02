from math import dist as Distance, isclose as IsClose, pi as HalfTurn

from convert.Geometry.Extrude.Trimmed.TrimMeasures import MeasureTrim
from convert.Geometry.Extrude.Trimmed.TrimOperand import ReadOperand, TrimOperand
from convert.Geometry.Extrude.Trimmed.TrimOrder import (
    JoinTolerance,
    MatchTrimEnds,
    WalkTrimRing,
)
from interchange.geometry.Models.GeometryCurves import ArcGeometry, LineGeometry
from interchange.geometry.Models.Sketch import Sketch, SketchEntity


# every path and boundary curve must remain an analytic segment with two distinct ends
def SlotOperand(Entity: SketchEntity) -> TrimOperand:
    Curve = Entity.geometry
    if not isinstance(Curve, (LineGeometry, ArcGeometry)):
        raise ValueError("Slot paths require lines or circular arcs")
    return ReadOperand(Curve)


# comparing the integrated boundary with the swept disk catches reversed caps and numerically unstable profiles
def SlotMeasures(Profile: Sketch, Width: float) -> tuple[float, float]:
    AxisCurve, *Boundary = Profile.entities
    Centerline = SlotOperand(AxisCurve)
    Geometry = Centerline.Geometry
    if isinstance(Geometry, ArcGeometry):
        Travel = Geometry.radius * (Geometry.end_angle - Geometry.start_angle)
    else:
        Travel = Distance(
            (Geometry.start.x, Geometry.start.y), (Geometry.end.x, Geometry.end.y)
        )
    Operands = tuple(SlotOperand(Entity) for Entity in Boundary)
    Tolerance = JoinTolerance(Operands)
    Endpoints = tuple(
        Point for Value in Operands for Point in (Value.Start, Value.Finish)
    )
    Matches = MatchTrimEnds(Endpoints, Tolerance)
    Points, RingUses = WalkTrimRing(Operands, Endpoints, Matches)
    AreaValue, Perimeter = MeasureTrim(Points, RingUses)
    DiskArea = HalfTurn * (Width / 2) * (Width / 2)
    if not IsClose(abs(AreaValue), Width * Travel + DiskArea) or not IsClose(
        Perimeter, 2 * Travel + HalfTurn * Width
    ):
        raise ValueError("Slot boundary disagrees with the construction path")
    return abs(AreaValue), Perimeter
