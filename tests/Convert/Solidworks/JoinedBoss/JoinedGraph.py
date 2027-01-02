from pytest import approx as NearValue

from convert.adapters.solidworks.Archive.Construction.PlanarMates.ReadLogItems import (
    ReadLogItems,
)
from convert.adapters.solidworks.Archive.Header.ReadNativeHeader import ReadHeaderGraph
from convert.adapters.solidworks.Archive.Objects.ArchiveNode import ArchiveNode
from convert.adapters.solidworks.Container.Container import SldprtArchive
from convert.adapters.solidworks.Core.TypedResolved.Chamfers.BindChamfer import (
    ReadSides,
)
from convert.adapters.solidworks.Core.TypedResolved.DepthOwner import DepthOwner
from convert.adapters.solidworks.Core.TypedResolved.NativeLink import NativeLink
from convert.adapters.solidworks.Core.TypedResolved.NativeNodeId import NativeNodeId
from convert.adapters.solidworks.Core.TypedResolved.NativeRecord import NativeRecord
from convert.adapters.solidworks.Core.TypedResolved.NativeRows import NativeRows
from convert.adapters.solidworks.Core.TypedResolved.ReadDepthOwner import ReadDepthOwner
from convert.adapters.solidworks.Core.TypedResolved.ReadNativeLink import ReadNativeLink
from convert.adapters.solidworks.Core.TypedResolved.ReadNativeName import ReadNativeName
from convert.adapters.solidworks.Core.TypedResolved.ReadParents import ReadParents
from convert.adapters.solidworks.Core.TypedResolved.RequireNative import RequireNative
from tests.Convert.Solidworks.JoinedBoss.MakeJoinedDoc import KStockBounds


# a single selected or produced body must point to a real object in the shared archive map
def SingleMember(Feature: ArchiveNode, Field: str, ClassName: str) -> ArchiveNode:
    Members = NativeRecord(Feature.FieldsValue[Field])
    assert Members["n"] == 1
    (Entry,) = NativeRows(Members["items"])
    return RequireNative(Entry["o"], ClassName)


# identical names cannot establish that the second boss consumed the actual first result
def AssertChain(LinkValue: NativeLink, First: ArchiveNode, Second: ArchiveNode) -> None:
    Manager = NativeRecord(LinkValue.ConfigValue.RootValue.FieldsValue["fd88"])
    Plate, Raised = (
        RequireNative(RowValue["o"], "moAtom_c")
        for RowValue in NativeRows(Manager["atoms"])
    )
    assert Plate is not Raised
    assert SingleMember(First, "f528", "moAtom_c") is Plate
    assert SingleMember(Second, "f530", "moAtom_c") is Plate
    assert SingleMember(Second, "f528", "moAtom_c") is Raised
    for Feature, Output, Consumed in ((First, Plate, 1), (Second, Raised, 0)):
        Fields = Output.FieldsValue
        assert Fields["f12c"] == Fields["f130"] == NativeNodeId(Feature)
        assert Fields["f144"] == Consumed
    Wrapper = SingleMember(Second, "f548", "moCompSolidBody_c")
    assert Wrapper.FieldsValue["f108"] == NativeNodeId(First)
    (Selected,) = NativeRows(Wrapper.FieldsValue["refs"])
    assert Selected["v"] == Plate.FieldsValue["f140"]


# each driving value is a full depth from the common support and each profile retains its own placed corners
def ReadBossDepth(
    LinkValue: NativeLink,
    Profile: ArchiveNode,
    Feature: ArchiveNode,
    Bounds: KStockBounds,
) -> DepthOwner:
    assert ReadParents(Feature) == (Profile,)
    LeftEdge, Bottom, Right, Upper, Depth = Bounds
    Corners = ((LeftEdge, Bottom), (Right, Bottom), (Right, Upper), (LeftEdge, Upper))
    for (Start, Finish), Expected, Following in zip(
        ReadSides(Profile).values(), Corners, Corners[1:] + Corners[:1], strict=True
    ):
        assert Start == NearValue(Expected, rel=1e-12, abs=1e-12)
        assert Finish == NearValue(Following, rel=1e-12, abs=1e-12)
    EndSpec = RequireNative(Feature.FieldsValue["f818"], "moEndSpec_c").FieldsValue
    assert (EndSpec["f08"], EndSpec["f0c"], EndSpec["f8c"], EndSpec["f128"]) == (
        1,
        0,
        0,
        1,
    )
    Display = RequireNative(EndSpec["f18"])
    Driver = ReadDepthOwner(LinkValue, Display)
    assert Driver.DepthValue.name == "D1"
    assert Driver.DepthValue.native_value == Depth * 0.001
    return Driver


# the root and model headers must agree about both allocated feature owners and their creation times
def AssertEvents(
    Header: ArchiveNode, First: ArchiveNode, Second: ArchiveNode, WrittenAt: int
) -> None:
    _, Plate, Raised = ReadLogItems(Header.FieldsValue["f20"], "moLogs_c")
    for Owner, Event in ((First, Plate), (Second, Raised)):
        assert Event.FieldsValue["id"] == NativeNodeId(Owner)
        assert Event.FieldsValue["name"] == ReadNativeName(Owner)
        (Stamp,) = ReadLogItems(Event, "moStamp_c")
        assert Stamp.FieldsValue["f18"] == WrittenAt


# decode the emitted archive so construction side references cannot conceal stale serialized ownership
def AssertJoined(
    Archive: SldprtArchive, Plate: KStockBounds, Raised: KStockBounds, WrittenAt: int
) -> None:
    Linked = ReadNativeLink(Archive, 0, ReadSource=False)
    assert Linked.ResolvedValue.ReportValue["completed"]
    Outline, First, Profile, Second = tuple(
        RequireNative(Entry) for Entry in Linked.ResolvedValue.RootsValue[-4:]
    )
    assert tuple(
        ReadNativeName(Entry) for Entry in (Outline, First, Profile, Second)
    ) == ("PlateSketch", "PlateBoss", "SeedSketch", "SeedBoss")
    assert (First.ClassValue.NameValue, First.FieldsValue["f810"]) == (
        "moExtrusion_c",
        -1,
    )
    assert (Second.ClassValue.NameValue, Second.FieldsValue["f810"]) == ("moICE_c", 0)
    BaseDrive = ReadBossDepth(Linked, Outline, First, Plate)
    JoinDrive = ReadBossDepth(Linked, Profile, Second, Raised)
    assert BaseDrive.DisplayValue is not JoinDrive.DisplayValue
    assert BaseDrive.HandleValue is not JoinDrive.HandleValue
    assert BaseDrive.Parameter is not JoinDrive.Parameter
    assert (
        BaseDrive.Dimension.FieldsValue["f50"] != JoinDrive.Dimension.FieldsValue["f50"]
    )
    AssertChain(Linked, First, Second)
    TopHeader = ReadHeaderGraph(Archive.require("Header2"), 19000)
    for Header in (TopHeader, Linked.ConfigValue.HeaderValue):
        AssertEvents(Header, First, Second, WrittenAt)
