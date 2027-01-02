from math import pi as HalfTurn, tau as FullTurn

from convert.Commands.Qualified.SlotSketches.FitSlotArc import FitSlotArc
from convert.Commands.Qualified.SlotSketches.SlotDesigns import (
    CenterArcSlot,
    ThreePointSlot,
)
from convert.adapters.solidworks.Archive.Construction.Styles.ReadStyleNum import (
    ReadStyleNum,
)
from interchange.geometry.Models.VectorPlane import PlaneVector


# unchecked coordinates can silently turn boolean inputs into valid lengths during circle fitting
def ReadArcPoint(Point: object) -> PlaneVector:
    if type(Point) is not PlaneVector:
        raise ValueError("arc slot coordinates require a planar vector")
    return PlaneVector(
        ReadStyleNum(Point.x, "arc slot x"),
        ReadStyleNum(Point.y, "arc slot y"),
    )


# both construction modes must preserve the authored sweep before offsets and caps are derived
def ResolveArc(Design: object) -> CenterArcSlot:
    if type(Design) is ThreePointSlot:
        return FitSlotArc(
            ReadArcPoint(Design.Start),
            ReadArcPoint(Design.Through),
            ReadArcPoint(Design.Finish),
            ReadStyleNum(Design.Width, "arc slot width"),
        )
    if type(Design) is not CenterArcSlot:
        raise ValueError("arc slot requires a centre or three point design")
    Start = ReadStyleNum(Design.StartAngle, "arc slot start angle")
    Sweep = ReadStyleNum(Design.Sweep, "arc slot sweep")
    if abs(Start) > HalfTurn or not 0 < abs(Sweep) < FullTurn:
        raise ValueError("arc slot requires a principal start angle and a partial turn")
    return CenterArcSlot(
        ReadArcPoint(Design.Center),
        ReadStyleNum(Design.Radius, "arc slot radius"),
        Start,
        Sweep,
        ReadStyleNum(Design.Width, "arc slot width"),
    )
