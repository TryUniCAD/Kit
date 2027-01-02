from dataclasses import replace as ReplaceValue
from math import atan2 as AngleFrom, cos as Cosine, pi as HalfTurn, sin as SineAngle
from typing import Literal, cast as CastValue

from pytest import approx as Approx, mark as TestMark, raises as RaisesError

from convert.api.PreviewSlot import PreviewSlot, StraightSlot
from interchange.geometry.Models.GeometryCurves import (
    ArcGeometry,
    LineGeometry,
    PointGeometry,
)
from interchange.geometry.Models.VectorPlane import PlaneVector
from tests.Convert.Solidworks.StraightSlots.AssertSlotBody import AssertSlotBody


# a translated three four five triangle gives independent tangent joins and cap extrema
def MakeSlopedSlot() -> StraightSlot:
    return StraightSlot(
        StartCenter=PlaneVector(-11.0, 7.0),
        Width=10.0,
        Length=25.0,
        LengthMode="centers",
        Heading=AngleFrom(4.0, 3.0),
        Depth=6.0,
    )


# the same translated slot must generate identical geometry under both length conventions
def TestSlotModes() -> None:
    Design = MakeSlopedSlot()
    Original = PreviewSlot(Design)
    Overall = PreviewSlot(ReplaceValue(Design, LengthMode="overall", Length=35.0))
    assert Original.Design == Design
    assert Overall.Design.LengthMode == "overall" and Overall.Design.Length == 35.0
    assert Original.Model == Overall.Model
    assert Original.Profile == Overall.Profile
    for Result in (Original, Overall):
        assert Result.CenterSpacing == 25.0 and Result.OverallLength == 35.0
        assert Result.Radius == 5.0
        assert (Result.EndCenter.x, Result.EndCenter.y) == Approx((4.0, 27.0))
        Center = Result.Centroid
        assert (Center.x, Center.y, Center.z) == Approx((-3.5, 17.0, 3.0))
        Bounds = Result.Topology.bounding_box
        assert Bounds is not None
        Lower, Upper = Bounds.minimum, Bounds.maximum
        assert (Lower.x, Lower.y, Lower.z) == Approx((-16.0, 2.0, 0.0))
        assert (Upper.x, Upper.y, Upper.z) == Approx((9.0, 32.0, 6.0))
        AssertSlotBody(Result, 25.0)


# the construction axis and midpoint locate the profile but neither can close the perimeter
def TestSlotRim() -> None:
    Profile = PreviewSlot(MakeSlopedSlot()).Profile
    Perimeter = ("slot/lower", "slot/end", "slot/upper", "slot/start")
    assert Profile.closed_profile_entity_ids == (Perimeter,)
    assert tuple(Entry.id for Entry in Profile.entities) == (
        "slot/axis",
        "slot/middle",
        *Perimeter,
    )
    assert {Entry.id for Entry in Profile.entities if Entry.construction} == {
        "slot/axis",
        "slot/middle",
    }
    Centerline, Middle, Lower, Right, Upper, LeftArc = (
        Entry.geometry for Entry in Profile.entities
    )
    assert isinstance(Middle, PointGeometry)
    assert (Middle.point.x, Middle.point.y) == Approx((-3.5, 17.0))
    for Segment, Expected in (
        (Centerline, (-11.0, 7.0, 4.0, 27.0)),
        (Lower, (-7.0, 4.0, 8.0, 24.0)),
        (Upper, (0.0, 30.0, -15.0, 10.0)),
    ):
        assert isinstance(Segment, LineGeometry)
        assert (
            Segment.start.x,
            Segment.start.y,
            Segment.end.x,
            Segment.end.y,
        ) == Approx(Expected, abs=1e-10)
    for Curve, Center, Normal in (
        (Right, (4.0, 27.0), (0.8, -0.6)),
        (LeftArc, (-11.0, 7.0), (-0.8, 0.6)),
    ):
        assert isinstance(Curve, ArcGeometry)
        assert (Curve.center.x, Curve.center.y) == Approx(Center)
        assert Curve.radius == 5.0 and Curve.end_angle - Curve.start_angle == Approx(
            HalfTurn
        )
        assert (Cosine(Curve.start_angle), SineAngle(Curve.start_angle)) == Approx(
            Normal
        )


# width edits move the far centre only when the overall span is held fixed
@TestMark.parametrize(("ModeName", "Spacing"), (("centers", 28.0), ("overall", 16.0)))
def TestSlotEdits(ModeName: Literal["centers", "overall"], Spacing: float) -> None:
    Design = StraightSlot(
        StartCenter=PlaneVector(4.0, -2.0),
        Width=8.0,
        Length=28.0,
        LengthMode=ModeName,
        Heading=0.0,
        Depth=7.0,
    )
    Original = PreviewSlot(Design)
    Wider = PreviewSlot(ReplaceValue(Original.Design, Width=12.0))
    AssertSlotBody(Wider, Spacing)
    assert Wider.EndCenter == PlaneVector(4.0 + Spacing, -2.0)
    Turned = PreviewSlot(
        ReplaceValue(
            Wider.Design,
            StartCenter=PlaneVector(-8.0, 6.0),
            Heading=-HalfTurn / 2,
            Length=36.0,
        )
    )
    AssertSlotBody(Turned, Spacing + 8.0)
    assert (Turned.EndCenter.x, Turned.EndCenter.y) == Approx((-8.0, -2.0 - Spacing))
    Deeper = PreviewSlot(ReplaceValue(Turned.Design, Depth=13.0))
    assert Deeper.Profile == Turned.Profile and Deeper.Model != Turned.Model
    AssertSlotBody(Deeper, Spacing + 8.0)
    Restored = ReplaceValue(
        Deeper.Design,
        StartCenter=Design.StartCenter,
        Width=Design.Width,
        Heading=Design.Heading,
        Length=Design.Length,
        Depth=Design.Depth,
    )
    assert PreviewSlot(Restored) == Original


# both signed half turns reach the same centre while preserving the authored heading
@TestMark.parametrize("Heading", (-HalfTurn, HalfTurn))
def TestEndAngles(Heading: float) -> None:
    Result = PreviewSlot(ReplaceValue(MakeSlopedSlot(), Heading=Heading))
    assert Result.Design.Heading == Heading
    assert (Result.EndCenter.x, Result.EndCenter.y) == Approx((-36.0, 7.0))
    AssertSlotBody(Result, 25.0)


# collapsed centres and invalid dimensions cannot define an editable slot with two distinct caps
def TestBadSlot() -> None:
    Design = MakeSlopedSlot()
    for Invalid in (
        ReplaceValue(Design, LengthMode=CastValue(Literal["overall"], "automatic")),
        ReplaceValue(Design, Length=0.0),
        StraightSlot(
            PlaneVector(0.125, 0.0), 0.02, 1.0000000000000002e-8, "centers", 0.0, 1.0
        ),
        StraightSlot(PlaneVector(0.0, 0.0), 10.0, 1.0, "centers", 0.0, 2.0**50),
        ReplaceValue(Design, LengthMode="overall", Length=10.0),
        ReplaceValue(Design, LengthMode="overall", Length=9.0),
        ReplaceValue(Design, Width=True),
        ReplaceValue(Design, Width=-1.0),
        ReplaceValue(Design, Depth=0.0),
        ReplaceValue(Design, Depth=float("inf")),
        ReplaceValue(Design, Heading=float("nan")),
        ReplaceValue(Design, Heading=HalfTurn + 0.01),
        ReplaceValue(Design, Heading=-HalfTurn - 0.01),
        ReplaceValue(Design, StartCenter=PlaneVector(0.0, float("nan"))),
        ReplaceValue(Design, StartCenter=PlaneVector(1e30, 0.0), Heading=0.0),
    ):
        with RaisesError(ValueError):
            _ = PreviewSlot(Invalid)


# a centre at an oblique heading must survive the same projection on hosts with different cosine libraries
def TestSlotAxis() -> None:
    Design = StraightSlot(PlaneVector(0, 0), 8, 32, "centers", 2 * HalfTurn / 3, 5)
    Result = PreviewSlot(Design)
    assert Result.EndCenter.x == -16.0 + 2.0**-47
    Bounds = Result.Topology.bounding_box
    assert Bounds is not None
    assert Bounds.minimum.x == Result.EndCenter.x - 4.0
    assert Bounds.maximum.x == 4.0
    AssertSlotBody(Result, 32.0)


# an otherwise resolvable solid must not silently round its independent depth driver
def TestSlotInteger() -> None:
    Design = StraightSlot(PlaneVector(0, 0), 64, 32, "centers", 0, 2**53)
    Result = PreviewSlot(Design)
    Bounds = Result.Topology.bounding_box
    assert Bounds is not None
    assert Bounds.maximum.z == Design.Depth
    with RaisesError(ValueError, match="loses precision"):
        _ = PreviewSlot(ReplaceValue(Design, Depth=2**53 + 1))
    with RaisesError(ValueError, match="loses precision"):
        _ = PreviewSlot(ReplaceValue(Design, StartCenter=PlaneVector(2**53 + 1, 0)))
