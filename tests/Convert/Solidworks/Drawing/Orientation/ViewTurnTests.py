from struct import pack_into as PackInto

from pytest import approx as NearValue, mark as TestMark, raises as RaisesError

from convert.adapters.solidworks.SheetInventory.LinkedView import LinkedView
from convert.adapters.solidworks.SheetInventory.Orientation.InspectRotation import (
    InspectRotation,
)
from convert.adapters.solidworks.SheetInventory.Placement.InspectViews import (
    InspectViews,
)
from interchange.geometry.Models.VectorSpace import SpaceVector
from tests.Convert.Solidworks.Drawing.Orientation.RotationInputs import (
    MakeIdentity,
    MakeTurn,
    OrientDrawing,
    OverlapDrawing,
)


# both identity encodings must retain the sole named owner and use the view scale
@TestMark.parametrize("Explicit", (False, True))
def TestIdentity(Explicit: bool) -> None:
    Payload, Offset = OrientDrawing(MakeIdentity(Explicit))
    Placement = InspectViews(Payload)
    Result = InspectRotation(Payload)
    assert Result.Inventory == Placement.Inventory
    (Sheet,) = Result.Inventory.Sheets
    (ModelView,) = Sheet.Views
    assert ModelView.NameValue == "Drawing View1"
    assert Result.Owner == LinkedView(4, "Sheet1", ModelView)
    assert (Result.Position,) == Placement.Positions
    Actual = Result.Transform
    assert Actual.Offset == Offset
    assert Actual.Direction == SpaceVector(0, 0, 1)
    assert Actual.Explicit is Explicit
    assert Actual.Matrix == ((1.0, 0.0, 0.0), (0.0, 1.0, 0.0), (0.0, 0.0, 1.0))
    assert Actual.Translation == SpaceVector(-0.005, -0.015, 0.01)
    assert Actual.Factor == 1.0
    Point = Result.Project(SpaceVector(0.017, 0.018, -0.015))
    assert (Point.x, Point.y) == NearValue((0.155, 0.07), abs=1e-14)


# only the matching centre supplies the rotation and the transpose determines the projection sign
def TestQuarterTurn() -> None:
    Unrelated = bytearray(MakeIdentity(False))
    PackInto("<d", Unrelated, 25, -0.025)
    Payload, Offset = OrientDrawing(bytes(Unrelated) + MakeTurn())
    Result = InspectRotation(Payload)
    Actual = Result.Transform
    assert Actual.Offset == Offset + len(Unrelated)
    assert Actual.Direction == SpaceVector(0, -1, 0)
    assert Actual.Explicit is True
    assert Actual.Matrix == ((1.0, 0.0, 0.0), (0.0, 0.0, -1.0), (0.0, 1.0, 0.0))
    assert Actual.Translation == SpaceVector(-0.005, 0.01, 0.015)
    Center = Result.Project(Result.Position.ModelCenter)
    assert (Center.x, Center.y) == (0.125, 0.0625)
    Point = Result.Project(SpaceVector(0.017, 0.018, -0.015))
    assert (Point.x, Point.y) == NearValue((0.155, 0.05), abs=1e-14)


# small deviations on either side of unity have different encodings and must retain the saved value
@TestMark.parametrize("Factor", (1.0 - 5e-10, 1.0 + 5e-10))
def TestNearUnity(Factor: float) -> None:
    Record = bytearray(MakeIdentity(False))
    PackInto("<d", Record, 49, Factor)
    Payload, _ = OrientDrawing(bytes(Record))
    assert InspectRotation(Payload).Transform.Factor == Factor


# complete transform records cannot resolve multiple owners or competing matches for one view
def TestPoseCount() -> None:
    Identity = MakeIdentity(False)
    for Records, Multiple in (
        (b"", False),
        (Identity[:-1], False),
        (Identity[:24] + b"\x02" + Identity[25:], False),
        (Identity + Identity, False),
        (Identity + MakeTurn(), False),
        (Identity, True),
        (Identity + MakeTurn(), True),
    ):
        Payload, _ = OrientDrawing(Records, Multiple)
        assert len(InspectViews(Payload).Positions) == (2 if Multiple else 1)
        with RaisesError(ValueError):
            _ = InspectRotation(Payload)


# each damaged record preserves the drawing inventory while invalidating a different transform field
@TestMark.parametrize(
    ("Offset", "Invalid"),
    (
        (16, -1.0),
        (16, 0.9),
        (16, float("nan")),
        (25, 1.1),
        (57, float("nan")),
        (97, -0.005002),
        (105, float("nan")),
        (121, 1.2),
        (121, float("nan")),
    ),
)
def TestBadPose(Offset: int, Invalid: float) -> None:
    Record = bytearray(MakeIdentity(True))
    PackInto("<d", Record, Offset, Invalid)
    Payload, _ = OrientDrawing(bytes(Record))
    with RaisesError(ValueError):
        _ = InspectRotation(Payload)


# a reflected frame can match the centre and have orthogonal unit rows without being a rotation
def TestReflection() -> None:
    Record = bytearray(MakeIdentity(True))
    PackInto("<d", Record, 25, -1.0)
    PackInto("<d", Record, 97, 0.005)
    Payload, _ = OrientDrawing(bytes(Record))
    with RaisesError(ValueError):
        _ = InspectRotation(Payload)


# an invalid coordinate must be refused even when the projection would discard its axis
def TestPointRange() -> None:
    Payload, _ = OrientDrawing(MakeIdentity(False))
    Result = InspectRotation(Payload)
    for Point in (SpaceVector(float("inf"), 0, 0), SpaceVector(0, 0, float("nan"))):
        with RaisesError(ValueError):
            _ = Result.Project(Point)


# a nearly unit saved scale stays visible even when the point operation treats it as one
@TestMark.parametrize(
    ("Scale", "Effective"),
    ((1.0 + 5e-9, 1.0), (1.0 - 5e-9, 1.0), (1.0 + 2e-8, 1.0 + 2e-8)),
)
def TestScaleBand(Scale: float, Effective: float) -> None:
    Payload, _ = OrientDrawing(MakeIdentity(False), Scale=Scale)
    Result = InspectRotation(Payload)
    assert Result.Position.Scale == Scale
    Projected = Result.Project(SpaceVector(0.505, 0.015, -0.01))
    assert Projected.x == 0.125 + 0.5 * Effective
    assert Projected.y == 0.0625


# valid framing bytes can complete an otherwise truncated near-zero direction or near-unit factor
@TestMark.parametrize("Explicit", (False, True))
@TestMark.parametrize("AtStart", (False, True))
def TestPoseBounds(Explicit: bool, AtStart: bool) -> None:
    Payload = OverlapDrawing(Explicit, AtStart)
    assert len(InspectViews(Payload).Positions) == 1
    with RaisesError(ValueError):
        _ = InspectRotation(Payload)
