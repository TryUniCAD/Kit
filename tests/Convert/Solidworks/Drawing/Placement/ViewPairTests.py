from struct import pack_into as PackInto

from pytest import mark as TestMark, raises as RaisesError

from convert.adapters.solidworks.SheetInventory.InspectSheets import InspectSheets
from convert.adapters.solidworks.SheetInventory.LinkedView import LinkedView
from convert.adapters.solidworks.SheetInventory.Placement.InspectViews import (
    InspectViews,
)
from interchange.geometry.Models.VectorSpace import SpaceVector
from tests.Convert.Solidworks.Drawing.DrawingInputs import ReadDrawing
from tests.Convert.Solidworks.Drawing.Placement.ViewPairInputs import (
    MakeViewPair,
    PlaceDrawing,
)


# equal centres preserve separate scales without implying an owner in either model index order
@TestMark.parametrize("Order", ((1, 2), (2, 1)))
def TestEqualPairs(Order: tuple[int, int]) -> None:
    First = MakeViewPair(0.125, 0.0625, 0.75)
    Second = MakeViewPair(0.125, 0.0625, 3.25)
    Display = b"prefix" + First + b"gap" + Second
    Payload = PlaceDrawing("coincident", Display, Order)
    Report = InspectViews(Payload)
    assert Report.Inventory == InspectSheets(Payload)
    Later, Earlier = Report.Inventory.Sheets
    assert (Later.SheetId, Earlier.SheetId) == (14, 4)
    assert Report.SoleOwner is None
    for Actual, Scale, Offset in zip(
        Report.Positions, (0.75, 3.25), (6, 425), strict=True
    ):
        assert (Actual.CenterX, Actual.CenterY) == (0.125, 0.0625)
        assert (Actual.Scale, Actual.Offset) == (Scale, Offset)


# swapping complete display pairs leaves the model index intact and cannot establish view ownership
def TestPairSwap() -> None:
    First = MakeViewPair(0.06, 0.17, 0.5)
    Second = MakeViewPair(0.19, 0.05, 2.5)
    Original = InspectViews(PlaceDrawing("multisheet", First + Second))
    Swapped = InspectViews(PlaceDrawing("multisheet", Second + First))
    assert Original.Inventory.Sheets == Swapped.Inventory.Sheets
    assert Original.SoleOwner is None
    assert Swapped.SoleOwner is None
    Centers = ((0.06, 0.17, 0.5), (0.19, 0.05, 2.5))
    for Report, Expected in ((Original, Centers), (Swapped, Centers[::-1])):
        Actual = tuple(
            (Point.CenterX, Point.CenterY, Point.Scale) for Point in Report.Positions
        )
        assert Actual == Expected
        assert tuple(Point.Offset for Point in Report.Positions) == (0, 416)


# multiple views on a single sheet still leave the display positions without individual owners
def TestModelOrder() -> None:
    Display = b"".join(MakeViewPair(Center, 0.06, 1.5) for Center in (0.04, 0.12, 0.2))
    Payload = PlaceDrawing("angled", Display, (3, 1, 2))
    Report = InspectViews(Payload)
    (Sheet,) = Report.Inventory.Sheets
    assert Sheet.Views == InspectSheets(ReadDrawing("angled")).Sheets[0].Views
    assert Report.SoleOwner is None
    assert tuple(Point.CenterX for Point in Report.Positions) == (0.04, 0.12, 0.2)


# a sole named view remains identifiable even when its centre lies beyond the sheet
def TestOffSheet() -> None:
    Display = bytearray(MakeViewPair(2.375, -0.625, 3.0))
    PackInto("<d", Display, 384, 2.375 + 5e-10)
    Result = InspectViews(PlaceDrawing("scale3", bytes(Display)))
    (Sheet,) = Result.Inventory.Sheets
    (Actual,) = Result.Positions
    (ModelView,) = Sheet.Views
    assert ModelView.NameValue == "Drawing View1"
    assert Result.SoleOwner == LinkedView(4, "Sheet1", ModelView)
    assert Sheet.ScaleNumerator / Sheet.ScaleDenominator == 2.0
    assert (Actual.CenterX, Actual.CenterY, Actual.Scale) == (2.375, -0.625, 3.0)
    assert (Actual.LowerX, Actual.LowerY, Actual.UpperX, Actual.UpperY) == (
        2.375 - 0.031,
        -0.625 - 0.022,
        2.375 + 0.031,
        -0.625 + 0.022,
    )
    assert Actual.ModelCenter == SpaceVector(0.005, 0.015, -0.01)
    assert Actual.ModelMaximum == SpaceVector(0.04, 0.02, 0.0)
    assert Actual.ModelMinimum == SpaceVector(-0.03, 0.01, -0.02)


# the count must match the view inventory and a shared twin cannot begin a second pair
def TestPairCount() -> None:
    Record = MakeViewPair(0.115, 0.07, 1.0)
    for Payload in (
        ReadDrawing("multisheet"),
        PlaceDrawing("multisheet", Record),
        PlaceDrawing("multisheet", Record + Record[:-1]),
        PlaceDrawing("multisheet", Record[:384] + Record),
        PlaceDrawing("orient-front", Record + Record),
    ):
        with RaisesError(ValueError):
            _ = InspectViews(Payload)


# two agreeing centres must still fit the coordinate range even at the accepted scale floor
def TestViewLimits() -> None:
    Record = MakeViewPair(0.0, 0.0, 0.01)
    (Actual,) = InspectViews(PlaceDrawing("orient-front", Record)).Positions
    assert Actual.Scale == 0.01
    for Center in (-1_000_000.0, 1_000_000.0):
        Record = MakeViewPair(Center, 0.0, 0.01)
        with RaisesError(ValueError):
            _ = InspectViews(PlaceDrawing("orient-front", Record))


# each corrupted field leaves one indexed model view without a complete consistent display pair
@TestMark.parametrize(
    ("Offset", "Invalid"),
    (
        (16, 0.1),
        (24, 2.0),
        (37, 0.4),
        (45, float("-inf")),
        (61, 0.0),
        (151, float("nan")),
        (159, 0.004),
        (199, 0.0),
        (384, 0.125 + 2e-9),
        (392, float("inf")),
        (400, -1.0),
        (408, 0.009),
        (408, 1000.0),
    ),
)
def TestBrokenPair(Offset: int, Invalid: float) -> None:
    Display = bytearray(MakeViewPair(0.125, 0.0625, 1.5))
    PackInto("<d", Display, Offset, Invalid)
    Payload = PlaceDrawing("orient-front", bytes(Display))
    assert len(InspectSheets(Payload).Sheets[0].Views) == 1
    with RaisesError(ValueError):
        _ = InspectViews(Payload)
