from pathlib import Path
from struct import pack as PackBytes, pack_into as PackInto

from pytest import mark as TestMark

from convert.adapters.solidworks import SldprtArchive
from convert.adapters.solidworks.Core.Adapter import SketchA
from convert.adapters.solidworks.Core.ParseDisplay import (
    KInformationStream,
    ParseDisplay,
)
from convert.adapters.solidworks.Core.Native import DecodeNative


# changing only a class tag preserves numeric agreement while invalidating a point pair
@TestMark.parametrize(
    ("Offset", "Format", "Value", "Token", "Accepted", "ExpectedKind"),
    (
        (16214, "H", 2, "native:80bc:4", True, "distance"),
        (16218, "B", 65, "native:80bc:4", True, "distance"),
        (
            16213,
            "21s",
            PackBytes("<HHH", 65535, 1, 15) + b"sgPntPntHorDist",
            "native:80bc:4",
            False,
            "distance",
        ),
        (16327, "H", 0x80BC, "native:80bc:4", True, "distance_y"),
        (16327, "H", 0x80BD, "native:80bd:4", False, "distance"),
        (16329, "H", 0, "native:80bc:0", False, "distance"),
        (7465, "d", 0.111, "native:80bc:4", False, "distance"),
        (7457, "d", 0.111, "native:80bc:4", True, "distance_y"),
    ),
)
def TestOperands(
    Offset: int,
    Format: str,
    Value: int | float | bytes,
    Token: str,
    Accepted: bool,
    ExpectedKind: str,
) -> None:
    Source = (
        Path(__file__).resolve().parents[5]
        / "re/solidworks/examples/Single Turbo Dual Overhead Cam V8 - KDP - 2024/SOPORTE DE SEGUIDOR DE VA\u0301LVULA.SLDPRT"
    )
    Archive = SldprtArchive.from_bytes(Source.read_bytes())
    Payload = bytearray(Archive.streams["Contents/Config-0-ResolvedFeatures"])
    PackInto("<" + Format, Payload, Offset, Value)
    Information = Archive.get(KInformationStream)
    assert Information is not None
    Model = DecodeNative(
        Archive.streams["swXmlContents/KeyWords"],
        bytes(Payload),
        Display=ParseDisplay(Information),
    )
    Native = next(Entry for Entry in Model.sketches if Entry.object_id == 23)
    Parameter = "sldprt:parameter:23:D4"
    Sketch = SketchA(Native, {Parameter})
    Relation = next(
        Entry
        for Entry in Sketch.constraints
        if Entry.id == "sldprt:constraint:23:dimension:D4"
    )
    assert Relation.kind == ExpectedKind
    if Offset in (16214, 16218):
        assert "native_distance_class" not in Relation.attributes
    else:
        assert Relation.attributes["native_distance_class"] == (
            "sgPntPntHorDist" if Offset == 16213 else "sgPntPntVertDist"
        )
    assert Relation.parameter_id == Parameter
    assert Relation.attributes["native_references"] == ("native:80bc:0", Token)
    assert Relation.attributes["native_value"] == 3.0
    assert tuple(Entry.entity_id for Entry in Relation.references) == (
        ("sldprt:sketch:23:native:6532", "sldprt:sketch:23:native:7391")
        if Accepted
        else ()
    )
