from dataclasses import replace as ReplaceValue
from math import pi as HalfTurn

from convert.Commands.Qualified.SlotSketches.SlotDesigns import (
    CenterArcSlot,
    ThreePointSlot,
)
from interchange.geometry.Models.VectorPlane import PlaneVector
from tests.Convert.Solidworks.SlotSketches.AssertSlotArc import AssertSlotArc
from tests.Convert.Solidworks.SlotSketches.RoundSlot import RoundSlot


# a signed major sweep and the catalogue quarter turn share both end centres but cover different regions
def TestCenterArc() -> None:
    Design = CenterArcSlot(PlaneVector(0.0, 0.0), 20.0, 0.0, HalfTurn / 2, 6.0)
    Quarter, Major = RoundSlot(Design, ReplaceValue(Design, Sweep=-1.5 * HalfTurn))
    AssertSlotArc(Quarter, 0.0, HalfTurn / 2, 69.0 * HalfTurn)
    AssertSlotArc(Major, 0.0, -1.5 * HalfTurn, 189.0 * HalfTurn)


# moving only the through point must exchange the two half circles while preserving both authored end centres
def TestThroughArc() -> None:
    Design = ThreePointSlot(
        PlaneVector(-20.0, 0.0), PlaneVector(0.0, 20.0), PlaneVector(20.0, 0.0), 6.0
    )
    Upper, Lower = RoundSlot(
        Design, ReplaceValue(Design, Through=PlaneVector(0.0, -20.0))
    )
    AssertSlotArc(Upper, HalfTurn, -HalfTurn, 129.0 * HalfTurn)
    AssertSlotArc(Lower, HalfTurn, HalfTurn, 129.0 * HalfTurn)


# a through point on the longer clockwise route must survive a change to the shorter counterclockwise route
def TestMajorArc() -> None:
    Design = ThreePointSlot(
        PlaneVector(20.0, 0.0), PlaneVector(-20.0, 0.0), PlaneVector(0.0, 20.0), 6.0
    )
    Major, Quarter = RoundSlot(
        Design, ReplaceValue(Design, Through=PlaneVector(12.0, 16.0))
    )
    AssertSlotArc(Major, 0.0, -1.5 * HalfTurn, 189.0 * HalfTurn)
    AssertSlotArc(Quarter, 0.0, HalfTurn / 2, 69.0 * HalfTurn)
