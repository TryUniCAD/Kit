from dataclasses import replace as ReplaceValue
from math import inf as Infinity, nextafter as NextFloat
from typing import cast as CastValue

from convert.adapters.solidworks.Core.Adapter import KSourceBytesKey
from convert.api.EditPartSizes import EditPartSizes
from convert.Commands.Qualified.Capsules.CapInput import (
    KCapDepth,
    KCapPoints,
    KCapUnits,
)
from convert.Commands.Qualified.ProjectPartJson import KPartSizes
from interchange.Enums.EnumUnits import UnitSystem
from tests.Convert.Solidworks.CapsuleEdits.ReadCapEdit import ReadCapEdit
from tests.Convert.Solidworks.CapsuleEdits.RefuseCapEdit import RefuseCapEdit


# a second valid archive with a different depth cannot justify the first solid even with its own matching digest
def TestCapSource() -> None:
    Original = ReadCapEdit("Front", UnitSystem.KMillimeter, True, True)
    Other = ReadCapEdit("Front", UnitSystem.KMillimeter, True, True, 0.02175)
    assert Original.source.sha256 != Other.source.sha256
    Swapped = {**Original.metadata, KSourceBytesKey: Other.metadata[KSourceBytesKey]}
    Forged = ReplaceValue(Original.source, sha256="0" * 64)
    for Document in (
        ReplaceValue(Original, metadata=Swapped),
        ReplaceValue(Original, metadata=Swapped, source=Other.source),
        ReplaceValue(Original, source=Forged),
        ReplaceValue(Original, brep=Other.brep),
        ReplaceValue(Original, bodies=Other.bodies),
    ):
        RefuseCapEdit(Document)


# single floating point changes in the original joins and depth must invalidate archive reconstruction after a legitimate edit
def TestCapProof() -> None:
    Original = ReadCapEdit("Top", UnitSystem.KMeter, False, False)
    (Driver,) = Original.parameters
    Edited = EditPartSizes(Original, {Driver.id: 20.25})
    Forged = ReplaceValue(Edited.source, sha256="0" * 64)
    RefuseCapEdit(ReplaceValue(Edited, source=Forged))
    Depth = Edited.metadata[KCapDepth]
    assert isinstance(Depth, float)
    Points = CastValue(tuple[tuple[float, float], ...], Edited.metadata[KCapPoints])
    assert len(Points) == 6 and Edited.metadata[KCapUnits] == "m"
    First = (NextFloat(Points[0][0], Infinity), Points[0][1])
    Alterations: tuple[dict[str, object], ...] = (
        {KCapPoints: (First, *Points[1:])},
        {KCapDepth: NextFloat(Depth, Infinity)},
        {KCapUnits: "mm"},
        {KPartSizes: {Driver.id: 20.25}},
        {KSourceBytesKey: Original.metadata[KSourceBytesKey]},
    )
    for Changes in Alterations:
        RefuseCapEdit(ReplaceValue(Edited, metadata={**Edited.metadata, **Changes}))


# reordered joins cannot turn a capsule without its source coordinates into an ordinary editable polygon
def TestCapRoute() -> None:
    Original = ReadCapEdit("Top", UnitSystem.KMeter, False, False)
    Edited = EditPartSizes(Original, {Original.parameters[0].id: 20.25})
    (Profile,) = Edited.sketches
    Lower, Right, Upper, LeftEnd = Profile.entities
    Reordered = ReplaceValue(Profile, entities=(Lower, Upper, Right, LeftEnd))
    Stripped = {
        KeyName: Value
        for KeyName, Value in Edited.metadata.items()
        if KeyName not in (KCapPoints, KCapDepth, KCapUnits)
    }
    for Sketch in (Profile, Reordered):
        RefuseCapEdit(ReplaceValue(Edited, metadata=Stripped, sketches=(Sketch,)))
