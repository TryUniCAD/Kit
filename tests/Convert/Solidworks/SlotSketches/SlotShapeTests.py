from dataclasses import replace as ReplaceValue
from math import pi as HalfTurn, tau as FullTurn

from pytest import raises as RaisesError

from convert.api.SketchSlot import EditSketchSlot, ReadSketchSlot, SketchSlot
from convert.Commands.Qualified.SlotSketches.SlotDesigns import (
    CenterArcSlot,
    KSlotDesign,
    LineSlot,
    ThreePointSlot,
)
from interchange.geometry.Models.VectorPlane import PlaneVector


# touching major turn caps invalidate a profile even when the centreline and both offset arcs are distinct
def TestSlotLimits() -> None:
    Origin = PlaneVector(0.0, 0.0)
    Linear = LineSlot(Origin, "start", 10.0, 30.0, "centers", 0.0)
    Radial = CenterArcSlot(Origin, 20.0, 0.0, HalfTurn / 2, 6.0)
    Points = ThreePointSlot(
        PlaneVector(-20.0, 0.0), PlaneVector(0.0, 20.0), PlaneVector(20.0, 0.0), 6.0
    )
    InvalidDesigns: tuple[KSlotDesign, ...] = (
        ReplaceValue(Linear, Width=0.0),
        ReplaceValue(Linear, LengthMode="overall", Length=10.0),
        ReplaceValue(
            Linear, Anchor=PlaneVector(0.125, 0.0), Length=1.0000000000000002e-8
        ),
        ReplaceValue(Radial, Sweep=0.0),
        ReplaceValue(Radial, Sweep=FullTurn),
        ReplaceValue(Radial, Width=40.0),
        ReplaceValue(Radial, Sweep=-FullTurn + 0.1),
        ReplaceValue(Radial, Sweep=5.0 * HalfTurn / 3, Width=20.0),
        ReplaceValue(Radial, Radius=float("nan")),
        ReplaceValue(Points, Through=Points.Start),
        ReplaceValue(Points, Through=Origin),
        ReplaceValue(Points, Through=PlaneVector(0.0, 1e-12)),
        ReplaceValue(Points, Finish=PlaneVector(True, 0.0)),
    )
    for Invalid in InvalidDesigns:
        with RaisesError(ValueError):
            _ = SketchSlot(Invalid)
    Short = ReplaceValue(Radial, Sweep=0.1)
    assert ReadSketchSlot(SketchSlot(Short)) == Short


# switching to an equivalent contour must not replace the independently editable control scheme
def TestSlotKinds() -> None:
    Origin = PlaneVector(0.0, 0.0)
    Linear = LineSlot(Origin, "start", 10.0, 30.0, "centers", 0.0)
    Middle = ReplaceValue(Linear, Anchor=PlaneVector(15.0, 0.0), AnchorMode="center")
    Radial = CenterArcSlot(Origin, 20.0, 0.0, HalfTurn / 2, 6.0)
    Points = ThreePointSlot(
        PlaneVector(20.0, 0.0), PlaneVector(12.0, 16.0), PlaneVector(0.0, 20.0), 6.0
    )
    Pairs: tuple[tuple[KSlotDesign, KSlotDesign], ...] = (
        (Linear, Middle),
        (Middle, Linear),
        (Radial, Points),
        (Points, Radial),
        (Linear, Radial),
    )
    for Source, Change in Pairs:
        Document = SketchSlot(Source)
        with RaisesError(ValueError):
            _ = EditSketchSlot(Document, Change)
        assert ReadSketchSlot(Document) == Source
