from struct import pack as PackValue, pack_into as PackInto

from pytest import approx as NearValue, mark as TestMark, raises as RaisesError

from convert.adapters.solidworks.Container.Container import BuildSldprt, SldprtArchive
from convert.adapters.solidworks.Container.Format import KeywordsStream
from convert.adapters.solidworks.Core.ParseDisplay import KInformationStream
from convert.adapters.solidworks.SheetInventory.Edges.InspectEdges import (
    InspectEdges,
    ProjectEdges,
)
from convert.adapters.solidworks.SheetInventory.InspectSheets import InspectSheets
from convert.adapters.solidworks.SheetInventory.LinkedView import LinkedView
from convert.adapters.solidworks.SheetInventory.Orientation.InspectRotation import (
    InspectRotation,
)
from interchange.geometry.Models.VectorSpace import SpaceVector
from tests.Convert.Solidworks.Drawing.DrawingInputs import ReadDrawing
from tests.Convert.Solidworks.Drawing.Edges.ViewEdgeInputs import (
    AddEdgeBlocks,
    MakeEdgeName,
    MakeSegments,
)
from tests.Convert.Solidworks.Drawing.Orientation.RotationInputs import (
    MakeTurn,
    OrientDrawing,
)


# named blocks retain stream order even when their sheets appear in reverse order without display positions
def TestEdgeOrder() -> None:
    First = MakeSegments() + MakeEdgeName(1)
    Second = MakeSegments(Third=True) + MakeEdgeName(2)
    Payload = AddEdgeBlocks(ReadDrawing("coincident"), First + Second)
    Report = InspectEdges(Payload)
    assert Report.Inventory == InspectSheets(Payload)
    Later, Earlier = Report.Inventory.Sheets
    Leading, Trailing = Report.Views
    assert Leading.Owner == LinkedView(4, "Sheet1", Earlier.Views[0])
    assert Trailing.Owner == LinkedView(14, "Sheet2", Later.Views[0])
    assert Leading.Block.NameValue == "Drawing View1"
    assert Trailing.Block.NameValue == "Drawing View2"
    assert (Leading.Block.CountOffset, Leading.Block.NameOffset) == (0, 276)
    assert (Trailing.Block.CountOffset, Trailing.Block.NameOffset) == (324, 804)
    assert tuple(Entry.Offset for Entry in Leading.Block.Edges) == (20, 224)
    assert tuple(Entry.Offset for Entry in Trailing.Block.Edges) == (344, 548, 752)
    Final = Trailing.Block.Edges[-1]
    assert Final.Start == SpaceVector(0.013, 0.019, -0.002)
    assert Final.End == SpaceVector(0.001, 0.011, -0.008)


# two sheets sharing a view name cannot assign a single complete vertex block to either owner
@TestMark.parametrize("Repeated", (b"Drawing View1", b"drawing view1"))
def TestEdgeOwners(Repeated: bytes) -> None:
    Source = ReadDrawing("coincident")
    Streams = SldprtArchive.from_bytes(Source).streams
    for Stream, Count in ((KeywordsStream, 2), (KInformationStream, 1)):
        assert Streams[Stream].count(b"Drawing View2") == Count
        Streams[Stream] = Streams[Stream].replace(b"Drawing View2", Repeated)
    Streams["Contents/VBLists"] = MakeSegments() + MakeEdgeName(1)
    Payload = BuildSldprt(Streams, Template=Source)
    with RaisesError(ValueError, match="drawing repeats a view name"):
        _ = InspectEdges(Payload)


# a quarter turn and a custom scale make the projected depth and segment direction observable
def TestEdgeSheet() -> None:
    Source, _ = OrientDrawing(MakeTurn())
    Payload = AddEdgeBlocks(Source, MakeSegments() + MakeEdgeName(1))
    (Saved,) = InspectEdges(Payload).Views
    Result = ProjectEdges(Payload)
    assert Result.View == InspectRotation(Payload)
    assert Result.View.Owner == Saved.Owner
    assert Result.Model == Saved.Block
    First, Second = Result.Model.Edges
    assert First.Start == SpaceVector(-0.005, 0.014, -0.014)
    assert First.End == Second.Start == SpaceVector(0.017, 0.018, -0.015)
    assert Second.End == SpaceVector(0.013, 0.019, -0.002)
    Leading, Trailing = Result.Segments
    assert (Leading.Start.x, Leading.Start.y) == NearValue((0.1, 0.0525), abs=1e-14)
    assert Leading.End == Trailing.Start
    assert (Leading.End.x, Leading.End.y) == NearValue((0.155, 0.05), abs=1e-14)
    assert (Trailing.End.x, Trailing.End.y) == NearValue((0.145, 0.0825), abs=1e-14)


# a segment parallel to the viewing direction remains distinct in model space
def TestEndOnEdge() -> None:
    Source, _ = OrientDrawing(MakeTurn())
    Records = MakeSegments()[:-24] + PackValue("<3d", 0.017, 0.019, -0.015)
    Payload = AddEdgeBlocks(Source, Records + MakeEdgeName(1))
    Result = ProjectEdges(Payload)
    Model = Result.Model.Edges[-1]
    Segment = Result.Segments[-1]
    assert Model.Start != Model.End
    assert Segment.Start == Segment.End


# named model segments cannot disambiguate a shared display centre or repair a stale model box
def TestEdgeLimits() -> None:
    Multiple, _ = OrientDrawing(MakeTurn(), Multiple=True)
    Single, _ = OrientDrawing(MakeTurn())
    Pairs = MakeSegments()
    Outside = bytearray(Pairs)
    PackInto("<d", Outside, 248, 0.040001)
    for Payload in (
        AddEdgeBlocks(Multiple, Pairs + MakeEdgeName(1) + Pairs + MakeEdgeName(2)),
        AddEdgeBlocks(Single, bytes(Outside) + MakeEdgeName(1)),
    ):
        assert InspectEdges(Payload).Views
        with RaisesError(ValueError):
            _ = ProjectEdges(Payload)


# complete segments cannot substitute for missing names or establish a unique count for competing blocks
def TestEdgeNames() -> None:
    Single = ReadDrawing("orient-front")
    Double = ReadDrawing("coincident")
    Records = MakeSegments()
    First = Records + MakeEdgeName(1)
    Second = Records + MakeEdgeName(2)
    for Payload in (
        Single,
        AddEdgeBlocks(Single, Records),
        AddEdgeBlocks(Single, Second),
        AddEdgeBlocks(Single, First + Second),
        AddEdgeBlocks(Single, First + First),
        AddEdgeBlocks(Double, First),
        AddEdgeBlocks(Single, Records + First),
    ):
        with RaisesError(ValueError):
            _ = InspectEdges(Payload)


# each count must describe a complete aligned block ending before its view label
def TestEdgeCounts() -> None:
    Source = ReadDrawing("orient-front")
    Records = MakeSegments()
    for Invalid in (
        b"\x00\x00" + Records,
        Records[:-8],
        PackValue("<I", 1) + Records[4:],
        PackValue("<I", 3) + Records[4:],
        PackValue("<I16x", 5001) + bytes(156).join((Records[20:68],) * 5001),
    ):
        Payload = AddEdgeBlocks(Source, Invalid + MakeEdgeName(1))
        with RaisesError(ValueError):
            _ = InspectEdges(Payload)


# the final endpoint must satisfy the same range and length rules as the first segment
@TestMark.parametrize(
    "Invalid",
    (
        (float("nan"), 0.019, -0.002),
        (0.013, float("inf"), -0.002),
        (0.013, 0.019, -1.0),
        (1.0, 0.019, -0.002),
        (0.017, 0.018, -0.015),
        (0.01700000001, 0.018, -0.015),
    ),
)
def TestEdgeEnds(Invalid: tuple[float, float, float]) -> None:
    Records = MakeSegments()[:-24] + PackValue("<3d", *Invalid)
    Payload = AddEdgeBlocks(ReadDrawing("orient-front"), Records + MakeEdgeName(1))
    with RaisesError(ValueError):
        _ = InspectEdges(Payload)


# the view suffix alone cannot bind a stale part or an ambiguous instance spelling
@TestMark.parametrize(
    "Model", ("poly5b-1", "poly5a", "poly5a-0", "poly5a-01", "part@poly5a-1")
)
def TestModelLabel(Model: str) -> None:
    Source, _ = OrientDrawing(MakeTurn())
    Label = f"{Model}@Drawing View1".encode("utf-16le")
    LabelBytes = PackValue("<BHB", 255, 65534, len(Label) // 2) + Label + bytes(4)
    Payload = AddEdgeBlocks(Source, MakeSegments() + LabelBytes)
    with RaisesError(ValueError):
        _ = InspectEdges(Payload)
    with RaisesError(ValueError):
        _ = ProjectEdges(Payload)


# full counted fields must exclude partial matches at both ends even when the visible ascii portion agrees
def TestLabelFrame() -> None:
    Source, _ = OrientDrawing(MakeTurn())
    Valid = MakeEdgeName(1)
    for Label in (
        MakeEdgeName(1, Model="époly5a"),
        MakeEdgeName(1, Suffix="é"),
        MakeEdgeName(1, Suffix="1"),
        bytes(4) + Valid[4:],
        Valid[:3] + bytes((Valid[3] - 1,)) + Valid[4:],
        Valid[:3] + bytes((Valid[3] + 1,)) + Valid[4:],
        Valid[:-4] + "é".encode("utf-16le") + bytes(4),
        Valid[:-5],
    ):
        Payload = AddEdgeBlocks(Source, MakeSegments() + Label)
        with RaisesError(ValueError):
            _ = InspectEdges(Payload)
        with RaisesError(ValueError):
            _ = ProjectEdges(Payload)
