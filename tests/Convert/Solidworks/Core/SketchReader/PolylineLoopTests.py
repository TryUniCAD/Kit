from pathlib import Path
from struct import pack_into as PackInto

from pytest import mark as TestMark

from interchange.Enums.EnumGeometry import GeometryKind
from interchange.geometry.Models.Sketch import Sketch as SketchModel

from convert.adapters.solidworks import SldprtArchive
from convert.adapters.solidworks.Core.Adapter import SketchA
from convert.adapters.solidworks.Core.ParseDisplay import (
    KInformationStream,
    ParseDisplay,
)
from convert.adapters.solidworks.Core.Native import DecodeNative


# a valid cycle needs reciprocal membership even when the endpoint coordinates still agree
@TestMark.parametrize(
    ("Offset", "Format", "Value", "Accepted", "Bound"),
    (
        (7882 + 88, "H", 1, True, True),
        (11436, "H", 0x814A, True, False),
        (7882 + 88, "H", 7, False, False),
        (7882 + 90, "i", 2, False, False),
        (7882 + 98, "H", 0x814B, False, False),
        (7882 - 4, "i", 6, False, False),
        (7882 + 74, "d", 0.0015, True, True),
        (7882 + 66, "d", -0.009, True, False),
        (8860 - 10, "H", 2, False, False),
        (8860 + 64, "H", 8, False, True),
        (8676 - 14, "i", 7, False, False),
        (6992 + 88, "H", 2, False, False),
    ),
)
def TestLoop(
    Offset: int, Format: str, Value: int | float, Accepted: bool, Bound: bool
) -> None:
    Source = (
        Path(__file__).resolve().parents[5]
        / "re/solidworks/examples/Single Turbo Dual Overhead Cam V8 - KDP - 2024/VA\u0301LVULA.SLDPRT"
    )
    Archive = SldprtArchive.from_bytes(Source.read_bytes())
    Payload = bytearray(Archive.streams["Contents/Config-0-ResolvedFeatures"])
    PackInto("<" + Format, Payload, Offset, Value)
    if Offset == 11436:
        PackInto("<H", Payload, 11448, Value)
    Information = Archive.get(KInformationStream)
    assert Information is not None
    Model = DecodeNative(
        Archive.streams["swXmlContents/KeyWords"],
        bytes(Payload),
        Display=ParseDisplay(Information),
    )
    Native = next(Entry for Entry in Model.sketches if Entry.object_id == 23)
    Sketch = SketchA(Native, {"sldprt:parameter:23:D3"})
    Relation = next(
        Entry
        for Entry in Sketch.constraints
        if Entry.id == "sldprt:constraint:23:dimension:D3"
    )
    assert (Relation.kind == "distance_x") == Bound
    if Bound:
        assert tuple(Entry.entity_id for Entry in Relation.references) == (
            "sldprt:sketch:23:native:7882",
            "sldprt:sketch:23:native:8044",
        )
    else:
        assert not Relation.references
    if not Accepted:
        assert not Sketch.closed_profile_entity_ids
        return
    AssertCycle(Sketch)


# the resolved cycle must preserve each source span and point identity
def AssertCycle(Sketch: SketchModel) -> None:
    (Cycle,) = Sketch.closed_profile_entity_ids
    assert len(set(Cycle)) == 6
    Entities = {Entry.id: Entry for Entry in Sketch.entities}
    assert all(isinstance(Entry.kind, GeometryKind) for Entry in Sketch.entities)
    assert all(Entities[EntityKey].kind == "line" for EntityKey in Cycle)
    Offsets: list[int] = []
    for EntityKey in Cycle:
        Provenance = Entities[EntityKey].provenance
        assert Provenance is not None
        Offsets.append(Provenance.spans[0].offset)
    assert tuple(Offsets) == (
        8758,
        8850,
        8942,
        9310,
        9126,
        9218,
    )
    assert sum(Entry.kind == "point" for Entry in Sketch.entities) == 6


# two local handles cannot establish a radial driver or justify extra fallback rectangles
@TestMark.parametrize(
    ("Asset", "Owner", "Groups"),
    (("BIELA.SLDPRT", 215, 0), ("CULATA_IZQUIERDO.SLDPRT", 140, 4)),
)
def TestOwnership(Asset: str, Owner: int, Groups: int) -> None:
    Source = (
        Path(__file__).resolve().parents[5]
        / "re/solidworks/examples/Single Turbo Dual Overhead Cam V8 - KDP - 2024"
        / Asset
    )
    Archive = SldprtArchive.from_bytes(Source.read_bytes())
    Payload = Archive.streams["Contents/Config-0-ResolvedFeatures"]
    Information = Archive.get(KInformationStream)
    assert Information is not None
    Model = DecodeNative(
        Archive.streams["swXmlContents/KeyWords"],
        Payload,
        Display=ParseDisplay(Information),
    )
    Native = next(Entry for Entry in Model.sketches if Entry.object_id == Owner)
    Dimension = next(Entry for Entry in Native.dimensions if Entry.name == "D3")
    assert len(Dimension.operands) == 2
    assert Dimension.kind == "length"
    Sketch = SketchA(Native, {f"sldprt:parameter:{Owner}:D3"})
    Relation = next(
        Entry
        for Entry in Sketch.constraints
        if Entry.id == f"sldprt:constraint:{Owner}:dimension:D3"
    )
    assert Relation.kind == "distance"
    assert len(Sketch.closed_profile_entity_ids) == Groups
    assert all(len(Cycle) == 4 for Cycle in Sketch.closed_profile_entity_ids)
