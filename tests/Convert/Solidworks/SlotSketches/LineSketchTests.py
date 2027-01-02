from dataclasses import replace as ReplaceValue
from math import pi as HalfTurn
from typing import Literal

from pytest import approx as Approx, mark as MarkTests

from convert.Commands.Qualified.SlotSketches.SlotDesigns import LineSlot
from interchange.geometry.Models.GeometryCurves import ArcGeometry, LineGeometry
from interchange.geometry.Models.VectorPlane import PlaneVector
from tests.Convert.Solidworks.SlotSketches.RoundSlot import RoundSlot


# the two catalogue anchors share dimensions but keep different cap positions on either side of the origin
@MarkTests.parametrize(
    ("Anchor", "First", "Final"), (("start", 0.0, 30.0), ("center", -15.0, 15.0))
)
def TestLineSketch(
    Anchor: Literal["start", "center"], First: float, Final: float
) -> None:
    Design = LineSlot(PlaneVector(0.0, 0.0), Anchor, 10.0, 30.0, "centers", 0.0)
    Before, After = RoundSlot(Design, ReplaceValue(Design, Width=6.0))
    for Profile, Radius, SlotArea in (
        (Before, 5.0, 300.0 + 25.0 * HalfTurn),
        (After, 3.0, 180.0 + 9.0 * HalfTurn),
    ):
        assert Profile.attributes["slot.area_mm2"] == Approx(SlotArea)
        assert Profile.attributes["slot.perimeter_mm"] == Approx(
            60.0 + 2.0 * HalfTurn * Radius
        )
        assert Profile.closed_profile_entity_ids == (
            ("slot/lower", "slot/end", "slot/upper", "slot/start"),
        )
        AxisLine, Lower, Finish, Upper, Start = (
            Entry.geometry for Entry in Profile.entities
        )
        assert AxisLine == LineGeometry(
            PlaneVector(First, 0.0), PlaneVector(Final, 0.0)
        )
        assert Lower == LineGeometry(
            PlaneVector(First, -Radius), PlaneVector(Final, -Radius)
        )
        assert Upper == LineGeometry(
            PlaneVector(Final, Radius), PlaneVector(First, Radius)
        )
        for Curve, Position in ((Start, First), (Finish, Final)):
            assert isinstance(Curve, ArcGeometry) and Curve.center == PlaneVector(
                Position, 0.0
            )
            assert (
                Curve.radius == Radius
                and Curve.end_angle - Curve.start_angle == Approx(HalfTurn)
            )


# an overall length edit must move both centres symmetrically around the fixed anchor
def TestLineOverall() -> None:
    Design = LineSlot(
        PlaneVector(4.0, -3.0), "center", 10.0, 40.0, "overall", HalfTurn / 2
    )
    Before, After = RoundSlot(Design, ReplaceValue(Design, Width=6.0))
    for Profile, Reach in ((Before, 15.0), (After, 17.0)):
        Segment = Profile.entities[0].geometry
        assert isinstance(Segment, LineGeometry)
        assert (Segment.start.x, Segment.start.y) == Approx((4.0, -3.0 - Reach))
        assert (Segment.end.x, Segment.end.y) == Approx((4.0, -3.0 + Reach))
    Original, Changed = RoundSlot(
        Design, ReplaceValue(Design, Length=30.0, LengthMode="centers")
    )
    assert Original.entities == Changed.entities
