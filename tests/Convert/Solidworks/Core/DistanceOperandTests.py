from pathlib import Path
from struct import pack_into as PackInto

from pytest import mark as TestMark

from convert.adapters.solidworks import SldprtArchive
from convert.adapters.solidworks.Core.Adapter import (
    KInformationStream,
    ParseDisplay,
    SketchA,
)
from convert.adapters.solidworks.Core.Native import DecodeNative


# changing only a class tag preserves numeric agreement while invalidating a point pair
@TestMark.parametrize(
    ("Offset", "Format", "Value", "Token", "Accepted"),
    (
        (16327, "H", 0x80BC, "native:80bc:4", True),
        (16327, "H", 0x80BD, "native:80bd:4", False),
        (16329, "H", 0, "native:80bc:0", False),
        (7465, "d", 0.111, "native:80bc:4", False),
        (7457, "d", 0.111, "native:80bc:4", True),
    ),
)
def TestDistanceOperands(
    Offset: int, Format: str, Value: int | float, Token: str, Accepted: bool
) -> None:
    Source = (
        Path(__file__).resolve().parents[4]
        / "re/solidworks/examples/Single Turbo Dual Overhead Cam V8 - KDP - 2024/SOPORTE DE SEGUIDOR DE VA\u0301LVULA.SLDPRT"
    )
    Archive = SldprtArchive.from_bytes(Source.read_bytes())
    Data = bytearray(Archive.streams["Contents/Config-0-ResolvedFeatures"])
    PackInto("<" + Format, Data, Offset, Value)
    Model = DecodeNative(
        Archive.streams["swXmlContents/KeyWords"],
        bytes(Data),
        Display=ParseDisplay(Archive.get(KInformationStream)),
    )
    Native = next(Item for Item in Model.sketches if Item.object_id == 23)
    Parameter = "sldprt:parameter:23:D4"
    Sketch = SketchA(Native, {Parameter})
    Rule = next(
        Item
        for Item in Sketch.constraints
        if Item.id == "sldprt:constraint:23:dimension:D4"
    )
    assert Rule.parameter_id == Parameter
    assert Rule.attributes["native_references"] == ("native:80bc:0", Token)
    assert Rule.attributes["native_value"] == 3.0
    assert tuple(Item.entity_id for Item in Rule.references) == (
        ("sldprt:sketch:23:native:6532", "sldprt:sketch:23:native:7391")
        if Accepted
        else ()
    )
