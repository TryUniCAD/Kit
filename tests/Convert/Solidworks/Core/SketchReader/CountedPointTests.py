from struct import pack as PackBytes, pack_into as PackInto

from pytest import mark as TestMark

from interchange.Enums.EnumGeometry import GeometryKind

from convert.adapters.solidworks.Core.Adapter import SketchMarkers
from convert.adapters.solidworks.Core.Native import DecodeNative, KCircleLocus
from tests.Convert.Solidworks.Core.InchIndex.OwnerFrame import OwnerFrame
from tests.Convert.Solidworks.Core.MarkerFrame import MarkerFrame


# point identities differ from table ordinals and from the following member identity
def PointStream(Scenario: str) -> bytes:
    Stream = bytearray(
        OwnerFrame("Planar", 20) + PackBytes("<i", 1 if Scenario == "Count" else 2)
    )
    for Index, Point in enumerate(((0.007, -0.002), (-0.003, 0.009))):
        Identity = 17 if Index == 0 or Scenario == "Duplicate" else 55
        Stream.extend(
            PackBytes("<Hii", 2 if Scenario == "Mode" and not Index else 0, 0, Identity)
        )
        Record = bytearray(MarkerFrame(Index) + bytes(40))
        Record[23:27] = KCircleLocus
        Record[88:92] = bytes(4)
        PackInto("<H", Record, 37, 4)
        PackInto("<d", Record, 48, 1.0)
        PackInto(
            "<Hdd", Record, 64, 0 if Scenario == "Tag" and not Index else 30, *Point
        )
        PackInto("<i", Record, 92, -2)
        if Index == 0 and Scenario == "Proxy":
            PackInto("<H", Record, 35, 3)
        if Index == 0 and Scenario == "Jet":
            PackInto("<H", Record, 128, 1)
        if Index == 0 and Scenario == "Handle":
            PackInto("<H", Record, 86, 3)
        if Index == 0 and Scenario == "Extra":
            Record.extend(bytes(2))
        Stream.extend(Record)
    Stream.extend(PackBytes("<iHii", 2 if Scenario == "Lines" else 1, 0, 0, 88))
    Stream.extend(MarkerFrame(1))
    return bytes(Stream)


# the projected document must bind each point to its own record independently of later headers
@TestMark.parametrize(
    "Scenario",
    (
        "Valid",
        "Count",
        "Duplicate",
        "Mode",
        "Tag",
        "Proxy",
        "Jet",
        "Handle",
        "Extra",
        "Lines",
    ),
)
def TestPointTable(Scenario: str) -> None:
    Model = DecodeNative(
        b'<Root><Sketch id="20" Name="Planar"/></Root>', PointStream(Scenario)
    )
    (Sketch,) = Model.sketches
    Entities, _ = SketchMarkers(Sketch, set(), {})
    Points = {
        Entry.attributes["point_slot"]: Entry
        for Entry in Entities
        if "point_slot" in Entry.attributes
    }
    if Scenario in ("Count", "Lines", "Duplicate"):
        assert not Points
        return
    assert Points[1].attributes["local_id"] == 55
    if Scenario != "Valid":
        assert 0 not in Points
        return
    assert Points[0].attributes["local_id"] == 17
    for Index, Entry in enumerate((Points[0], Points[1])):
        assert isinstance(Entry.kind, GeometryKind)
        assert Entry.kind == "point"
        assert Entry.attributes["relation_count"] == Index
        assert Entry.provenance is not None
        assert Entry.provenance.spans[0].offset == Sketch.markers[Index].offset - 10
        assert Entry.provenance.spans[0].length == 142
