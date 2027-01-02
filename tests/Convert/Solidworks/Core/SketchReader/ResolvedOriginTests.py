from pathlib import Path
from struct import pack_into as PackInto

from pytest import mark as TestMark

from interchange.Enums.EnumGeometry import GeometryKind

from convert.adapters.solidworks import SldprtArchive
from convert.adapters.solidworks.Core.Adapter import SketchA
from convert.adapters.solidworks.Core.ParseDisplay import (
    KInformationStream,
    ParseDisplay,
)
from convert.adapters.solidworks.Core.Native import DecodeNative


# the proxy wrapper and its origin handle must agree even when geometry still matches
@TestMark.parametrize(
    ("Offset", "Format", "Value", "Accepted"),
    (
        (122, "I", 5, True),
        (216, "H", 88, True),
        (-10, "H", 0, False),
        (37, "H", 0x814C, False),
        (43, "H", 3, False),
        (122, "I", 6, False),
        (126, "I", 0, False),
        (130, "H", 0x813E, False),
        (132, "H", 1, False),
        (134, "i", 1, False),
        (215, "B", 12, False),
        (269, "H", 0, False),
        (271, "d", 0.001, False),
        (279, "d", 0.001, False),
        (333, "H", 1, False),
    ),
)
def TestOrigin(Offset: int, Format: str, Value: int | float, Accepted: bool) -> None:
    Source = (
        Path(__file__).resolve().parents[5]
        / "re/solidworks/examples/Single Turbo Dual Overhead Cam V8 - KDP - 2024/CUBIERTA.SLDPRT"
    )
    Archive = SldprtArchive.from_bytes(Source.read_bytes())
    Payload = bytearray(Archive.streams["Contents/Config-0-ResolvedFeatures"])
    PackInto("<" + Format, Payload, 24057 + Offset, Value)
    Information = Archive.get(KInformationStream)
    assert Information is not None
    Model = DecodeNative(
        Archive.streams["swXmlContents/KeyWords"],
        bytes(Payload),
        Display=ParseDisplay(Information),
    )
    Native = next(Entry for Entry in Model.sketches if Entry.object_id == 53)
    Parameter = "sldprt:parameter:53:D4"
    Sketch = SketchA(Native, {Parameter})
    Relation = next(
        Entry
        for Entry in Sketch.constraints
        if Entry.id == "sldprt:constraint:53:dimension:D4"
    )
    assert Relation.parameter_id == Parameter
    assert Relation.attributes["native_references"] == (
        "native:813d:4",
        "native:813d:9",
    )
    assert Relation.attributes["native_value"] == 25.4
    Point = next(
        Entry
        for Entry in Sketch.entities
        if Entry.id == "sldprt:sketch:53:native:24057"
    )
    if not Accepted:
        assert "origin_feature_id" not in Point.attributes
        assert not Relation.references
        return
    assert Point.attributes["origin_feature_id"] == 5
    assert Point.attributes["origin_point_slot"] == 0
    assert isinstance(Point.kind, GeometryKind)
    assert Point.kind == "point"
    assert Point.provenance is not None
    assert Point.provenance.spans[0].offset == 24047
    assert Point.provenance.spans[0].length == 347
    assert Relation.kind == "distance_x"
    assert tuple(Entry.entity_id for Entry in Relation.references) == (
        "sldprt:sketch:53:native:23327",
        Point.id,
    )
