from struct import pack as PackBytes, pack_into as PackInto

from pytest import mark as TestMark

from interchange.Enums.EnumGeometry import GeometryKind

from convert.adapters.solidworks.Core.Adapter import SketchMarkers
from convert.adapters.solidworks.Core.Native import (
    DecodeNative,
    KCircleLocus,
    KPointLocus,
)
from tests.Convert.Solidworks.Core.InchIndex.OwnerFrame import OwnerFrame
from tests.Convert.Solidworks.Core.MarkerFrame import MarkerFrame


# generated coordinates are independent of retained documents and include an oblique line
def ProjectedStream(Scenario: str) -> bytes:
    Stream = bytearray(OwnerFrame("View", 20) + bytes(14))
    PackInto("<I", Stream, len(Stream) - 14, 1 if Scenario == "Count" else 2)
    for Index, Point in enumerate(((7.0, -4.0), (12.0, 9.0))):
        Row = bytearray(MarkerFrame(0, Point) + bytes(50))
        Row[23:27] = KCircleLocus
        PackInto("<I", Row, len(Row) - 4, Index + 2)
        Stream.extend(Row)
    PackInto("<I", Stream, len(Stream) - 14, 0 if Scenario == "Segments" else 1)
    Edge = bytearray(MarkerFrame(1))
    Edge[23:27] = KPointLocus
    Edge.extend(
        b"\xff\xff\x01\x00\x14\x00moLineBackedUpData_c"
        if Scenario != "Class"
        else bytes(26)
    )
    Edge.extend(
        PackBytes("<Hddd", 0x8311, 0.007, -0.004, 0.001 if Scenario == "Plane" else 0.0)
    )
    Edge.extend(
        PackBytes(
            "<Hddd",
            0x8312 if Scenario == "PointClass" else 0x8311,
            0.011 if Scenario == "Cache" else 0.012,
            0.009,
            0.0,
        )
    )
    Edge.extend(bytes(14) + b"\xff\xfe\xff\x04" + "Edge".encode("utf-16le"))
    Edge.extend(PackBytes("<B2xdd8x", 4, 0.0, 1.0))
    Edge.extend(
        PackBytes(
            "<HH4xd2x",
            1 if Scenario == "Swap" else 0,
            0 if Scenario == "Swap" else 1,
            -1.0,
        )
    )
    if Scenario == "Duplicate":
        Edge.extend(b"\xff\xfe\xff\x04" + "Edge".encode("utf-16le"))
    return bytes(Stream + Edge)


# native decoding and sketch projection must agree on geometry while retaining the external reference
@TestMark.parametrize(
    "Scenario",
    (
        "Valid",
        "Swap",
        "Class",
        "Cache",
        "Plane",
        "Count",
        "Segments",
        "Duplicate",
        "PointClass",
    ),
)
def TestProjectedSketch(Scenario: str) -> None:
    Model = DecodeNative(
        b'<Root><Sketch id="20" Name="View"/></Root>', ProjectedStream(Scenario)
    )
    (Sketch,) = Model.sketches
    Entities, _ = SketchMarkers(Sketch, set(), {})
    assert all(isinstance(Item.kind, GeometryKind) for Item in Entities)
    Last = Entities[-1]
    if Scenario == "Valid":
        assert [Item.kind for Item in Entities] == ["point", "point", "line"]
        assert Last.attributes["projected_handles"] == (0, 1)
        assert Last.attributes["record_data"] == Sketch.markers[-1].data
        assert Last.attributes["external_edge"] == "unqualified"
    else:
        assert "projected_handles" not in Last.attributes
        assert Last.kind == "native"
