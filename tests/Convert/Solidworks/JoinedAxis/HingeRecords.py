from convert.adapters.solidworks.Archive.Construction.PlanarMates.ReadLogItems import (
    ReadLogItems,
)
from convert.adapters.solidworks.Archive.Header.ReadNativeHeader import ReadHeaderGraph
from convert.adapters.solidworks.Archive.Objects.ArchiveNode import ArchiveNode
from convert.adapters.solidworks.Container.Container import SldprtArchive
from convert.adapters.solidworks.Container.Format import KeywordsStream
from convert.adapters.solidworks.Core.Native import ParseXml
from convert.adapters.solidworks.Core.TypedResolved.NativeNodeId import NativeNodeId
from convert.adapters.solidworks.Core.TypedResolved.NativeRecord import NativeRecord
from convert.adapters.solidworks.Core.TypedResolved.ReadNativeLink import ReadNativeLink
from convert.adapters.solidworks.Core.TypedResolved.ReadNativeName import ReadNativeName
from convert.adapters.solidworks.Core.TypedResolved.RequireNative import RequireNative
from tests.Convert.Solidworks.JoinedBoss.JoinedGraph import AssertChain, ReadBossDepth
from tests.Convert.Solidworks.JoinedBoss.MakeJoinedDoc import KStockBounds


# each selected reference must address its own principal plane and preserve that plane display rectangle
def AssertPick(
    Wrapper: object,
    Datum: ArchiveNode,
    Center: tuple[float, float, float],
    Borders: tuple[float, float, float, float],
) -> None:
    Picked = RequireNative(Wrapper, "moPlaneRef_w").FieldsValue
    Target = RequireNative(Picked["f58"], "moCompRefPlane_c")
    assert NativeRecord(Target.FieldsValue["ff0"])["f00"] == NativeNodeId(Datum)
    Source = RequireNative(
        Datum.FieldsValue["f6f8"], "moDefaultRefPlnData_c"
    ).FieldsValue
    assert Source["display_root"] == dict(zip("xyz", Center, strict=True))
    assert tuple(Source[Field] for Field in ("b0", "b1", "b2", "b3")) == Borders
    assert tuple(Picked[Field] for Field in ("fb0", "fb8", "fc0", "fc8")) == Borders


# each disclosed interval is measured before the angled plane and uses the first selected display for clipping
def AssertClip(
    Hinge: ArchiveNode,
    Planes: dict[str, ArchiveNode],
    Start: float,
    Finish: float,
    Depth: float,
) -> None:
    Fields = RequireNative(
        Hinge.FieldsValue["f700"], "moPlaneInterAxisData_c"
    ).FieldsValue
    assert (
        Fields["f18"] == Hinge.FieldsValue["f6c0"] == {"x": 0.0, "y": 0.0, "z": Start}
    )
    assert Fields["f30"] == {"x": 0.0, "y": 0.0, "z": Finish}
    assert (Fields["f08"], Fields["f10"]) == (Start, -Finish)
    assert Fields["f50"] == {"x": 0.0, "y": 0.0, "z": -1.0}
    assert Fields["f68"] == {"x": 0.0, "y": 0.0, "z": 0.0}
    Middle = Depth * 0.5
    Margin = Middle + Depth * 0.05
    AssertPick(
        Fields["f80"],
        Planes["Top Plane"],
        (0.06, 0.0, Middle),
        (0.066, -0.066, Margin, -Margin),
    )
    Border = 0.049499999999999995
    AssertPick(
        Fields["f88"],
        Planes["Right Plane"],
        (0.0, 0.045, Middle),
        (Margin, -Margin, Border, -Border),
    )


# the final event in both physical headers must identify the same axis as the keyword index
def AssertHingeLog(
    Header: ArchiveNode, Features: tuple[ArchiveNode, ...], WrittenAt: int
) -> None:
    Events = ReadLogItems(Header.FieldsValue["f20"], "moLogs_c")
    for Owner, Event in zip(Features, Events[1:], strict=True):
        assert Event.FieldsValue["id"] == NativeNodeId(Owner)
        assert Event.FieldsValue["name"] == ReadNativeName(Owner)
        (Stamp,) = ReadLogItems(Event, "moStamp_c")
        assert Stamp.FieldsValue["f18"] == WrittenAt


# decoding the emitted streams exposes broken aliases hidden by an otherwise consistent constructor graph
def AssertHinge(
    Archive: SldprtArchive,
    Plate: KStockBounds,
    Raised: KStockBounds,
    WrittenAt: int,
    Start: float,
    Finish: float,
) -> None:
    Linked = ReadNativeLink(Archive, 0, ReadSource=False)
    assert Linked.ResolvedValue.ReportValue["completed"]
    Roots = Linked.ResolvedValue.RootsValue
    assert len(Roots) == 22
    Planes = {
        ReadNativeName(Entry): Entry
        for Entry in Roots
        if Entry is not None and Entry.ClassValue.NameValue == "moRefPlane_c"
    }
    assert set(Planes) == {"Top Plane", "Right Plane", "Front Plane"}
    Outline, First, Profile, Second = (RequireNative(Entry) for Entry in Roots[-5:-1])
    Hinge = RequireNative(Roots[-1], "moRefAxis_c")
    _ = ReadBossDepth(Linked, Outline, First, Plate)
    _ = ReadBossDepth(Linked, Profile, Second, Raised)
    AssertChain(Linked, First, Second)
    AssertClip(Hinge, Planes, Start, Finish, Raised[4] * 0.001)
    Header = ReadHeaderGraph(Archive.require("Header2"), 19000)
    for Owner in (Header, Linked.ConfigValue.HeaderValue):
        AssertHingeLog(Owner, (First, Second, Hinge), WrittenAt)
    Keywords = ParseXml(Archive.require(KeywordsStream))
    (Indexed,) = Keywords.findall("Feature[@Type='Axis']")
    assert Indexed.get("Name") == ReadNativeName(Hinge) == "HingeAxis"
    assert Indexed.get("id") == str(NativeNodeId(Hinge))
