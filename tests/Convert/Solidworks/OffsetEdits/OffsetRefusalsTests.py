from dataclasses import replace as ReplaceValue
from math import inf as Infinity, nextafter as NextFloat

from pytest import raises as ExpectError

from convert.adapters.solidworks.Core.Adapter import KSourceBytesKey
from convert.api.EditPartSizes import EditPartSizes
from convert.api.SetOffsetSide import SetOffsetSide
from convert.Commands.Qualified.ProjectPartJson import KPartSizes
from interchange.Features.FeatureExtrude import ExtrudeFeature
from tests.Convert.Solidworks.OffsetEdits.OffGuardCheck import OffGuardCheck
from tests.Convert.Solidworks.OffsetEdits.OffGuardRead import OffGuardRead


# all three positive lengths need unambiguous driver ids even when a batch includes another valid change
def TestOffRanges() -> None:
    Original = OffGuardRead("Top", False)
    Edited = SetOffsetSide(Original, False)
    for Document in (Original, Edited):
        Before = Document.to_json()
        Offset, Radius, Depth = Document.parameters
        Invalid: tuple[dict[str, float], ...] = (
            {},
            {Offset.id: 12.5, "D1": 7.0},
            {Offset.id: -12.5},
            {Radius.id: True},
            {Depth.id: 0.0},
            {Radius.id: 5.0, Depth.id: Infinity},
        )
        for Changes in Invalid:
            with ExpectError(ValueError):
                _ = EditPartSizes(Document, Changes)
        assert Document.to_json() == Before


# even an authentic second archive and matching digest cannot attest the first archive geometry
def TestOffSource() -> None:
    Original = OffGuardRead("Front", True)
    Other = OffGuardRead("FrontFlip", True)
    assert Original.source.sha256 != Other.source.sha256
    Swapped = {**Original.metadata, KSourceBytesKey: Other.metadata[KSourceBytesKey]}
    Forged = ReplaceValue(Original.source, sha256="0" * 64)
    (Solid,) = Original.bodies
    Stale = ReplaceValue(Solid, topology=ReplaceValue(Solid.topology, volume=1.0))
    for Document in (
        ReplaceValue(Original, metadata=Swapped),
        ReplaceValue(Original, metadata=Swapped, source=Other.source),
        ReplaceValue(Original, source=Forged),
        ReplaceValue(Original, bodies=(Stale,)),
    ):
        OffGuardCheck(Document)


# a valid side change cannot justify an unrelated carrier pose circle radius or extrusion direction
def TestOffGeometry() -> None:
    Original = OffGuardRead("Right", False)
    Offset, Radius, Depth = Original.parameters
    First = EditPartSizes(Original, {Offset.id: 15, Radius.id: 4, Depth.id: 20})
    Edited = EditPartSizes(First, {Offset.id: 21, Radius.id: 6, Depth.id: 25})
    Flipped = SetOffsetSide(Edited, True)
    Datum, Extrusion = Edited.feature_timeline
    Definition = Extrusion.definition
    assert isinstance(Definition, ExtrudeFeature)
    Backward = ReplaceValue(
        Extrusion, definition=ReplaceValue(Definition, reversed=True)
    )
    for Document in (
        ReplaceValue(Edited, feature_timeline=Flipped.feature_timeline),
        ReplaceValue(Edited, support_planes=First.support_planes),
        ReplaceValue(Edited, sketches=First.sketches),
        ReplaceValue(Edited, feature_timeline=(Datum, First.feature_timeline[-1])),
        ReplaceValue(Edited, feature_timeline=(Datum, Backward)),
    ):
        OffGuardCheck(Document)


# the original side and exact metre values must remain bound to the archive after both size and side edits
def TestOffProof() -> None:
    Original = OffGuardRead("Top", False)
    Offset, Radius, Depth = Original.parameters
    Changed = EditPartSizes(Original, {Radius.id: 7.5})
    Edited = SetOffsetSide(Changed, False)
    Forged = ReplaceValue(Edited.source, sha256="0" * 64)
    OffGuardCheck(ReplaceValue(Edited, source=Forged))
    Sizes = {Entry.id: Entry.value.value for Entry in Edited.parameters}
    Distance = Offset.attributes["native_value"]
    Length = Depth.attributes["native_value"]
    assert isinstance(Distance, float) and isinstance(Length, float)
    assert Edited.metadata[KPartSizes] != Sizes
    assert Edited.metadata["solidworks.offset_reversed"] is True
    assert Edited.metadata["solidworks.offset_metres"] == (Distance, Length)
    Alterations: tuple[dict[str, object], ...] = (
        {KPartSizes: Sizes},
        {"solidworks.offset_reversed": False},
        {"solidworks.offset_metres": (NextFloat(Distance, Infinity), Length)},
        {"solidworks.offset_metres": (Distance, NextFloat(Length, Infinity))},
        {"unverified": True},
    )
    for Changes in Alterations:
        OffGuardCheck(ReplaceValue(Edited, metadata={**Edited.metadata, **Changes}))
