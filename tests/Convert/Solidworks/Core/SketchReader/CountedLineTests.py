from struct import pack as PackBytes, pack_into as PackInto

from pytest import mark as TestMark

from interchange.Enums.EnumGeometry import GeometryKind

from convert.adapters.solidworks.Core.Adapter import SketchMarkers
from convert.adapters.solidworks.Core.Native import DecodeNative, KPointLocus
from tests.Convert.Solidworks.Core.InchIndex.OwnerFrame import OwnerFrame
from tests.Convert.Solidworks.Core.MarkerFrame import MarkerFrame


# generated members keep the relation tally independent of the line mode and point order
def BuildLineStream(Scenario: str) -> bytes:
    Stream = bytearray(
        OwnerFrame("Axis", 20) + PackBytes("<i", 1 if Scenario == "Points" else 2)
    )
    for Index, Point in enumerate(((0.007, -0.002), (-0.003, 0.009))):
        Stream.extend(PackBytes("<Hii", 0, Index, Index + 1))
        Record = bytearray(MarkerFrame(0) + bytes(40))
        Record[23:27] = KPointLocus
        PackInto("<Hdd", Record, 64, 30, *Point)
        Stream.extend(Record)
    Stream.extend(
        PackBytes(
            "<iHii",
            0 if Scenario == "Lines" else 1,
            0 if Scenario == "Mode" else 2,
            0,
            9,
        )
    )
    EdgeValue = bytearray(MarkerFrame(3 if Scenario == "Tally" else 1)[:82])
    EdgeValue[23:27] = KPointLocus
    PackInto("<H", EdgeValue, 27, 2)
    PackInto(
        "<HH",
        EdgeValue,
        37,
        4 if Scenario == "Flags" else 12,
        512 if Scenario == "Vector" else 0,
    )
    PackInto("<d", EdgeValue, 48, 1.0)
    Endpoints = (
        (1, 0)
        if Scenario == "Swap"
        else (
            (0, 0)
            if Scenario == "Coincident"
            else (0, 2) if Scenario == "Index" else (0, 1)
        )
    )
    PackInto(
        "<HHHHdH",
        EdgeValue,
        64,
        *Endpoints,
        0,
        0,
        0.0 if Scenario == "Scale" else -1.0,
        0,
    )
    return bytes(
        Stream + EdgeValue + PackBytes("<i", 1 if Scenario == "Text" else 0) + bytes(42)
    )


# native sketch decoding must retain ordered line coordinates and refuse malformed member layouts
@TestMark.parametrize(
    "Scenario",
    (
        "Valid",
        "Swap",
        "Tally",
        "Points",
        "Lines",
        "Mode",
        "Flags",
        "Vector",
        "Coincident",
        "Index",
        "Scale",
        "Text",
    ),
)
def TestCountedLine(Scenario: str) -> None:
    Model = DecodeNative(
        b'<Root><Sketch id="20" Name="Axis"/></Root>', BuildLineStream(Scenario)
    )
    (Sketch,) = Model.sketches
    Entities, _ = SketchMarkers(Sketch, set(), {})
    Lines = [Entry for Entry in Entities if Entry.attributes.get("line_mode") == 2]
    if Scenario not in ("Valid", "Swap", "Tally"):
        assert not Lines
        return
    (LineValue,) = Lines
    assert isinstance(LineValue.kind, GeometryKind)
    assert LineValue.kind == "line" and LineValue.construction
    assert LineValue.attributes["relation_count"] == (3 if Scenario == "Tally" else 1)
    assert LineValue.attributes["endpoint_indices"] == (
        (1, 0) if Scenario == "Swap" else (0, 1)
    )
