from collections.abc import Mapping
from dataclasses import replace as ReplaceValue
from math import inf as Infinity, nextafter as NextFloat
from typing import cast as CastValue

from convert.adapters.solidworks.Core.Adapter import KSourceBytesKey
from convert.api.EditPartSizes import EditPartSizes
from convert.Commands.Qualified.Pockets.PocketInput import KPocketMetres
from convert.Commands.Qualified.ProjectPartJson import KPartSizes
from tests.Convert.Solidworks.PocketEdits.ReadPocketEdit import ReadPocketEdit
from tests.Convert.Solidworks.PocketEdits.RefusePocket import RefusePocket


# a second legitimate pocket archive cannot authenticate the original geometry after a change of floor height
def TestPocketBytes() -> None:
    Original = ReadPocketEdit("SdkPocketFree", False, True)
    Deeper = ReadPocketEdit("SdkPocketFree", False, True, 6.125)
    assert Original.source.sha256 != Deeper.source.sha256
    Swapped = {**Original.metadata, KSourceBytesKey: Deeper.metadata[KSourceBytesKey]}
    for Changed in (
        ReplaceValue(Original, metadata=Swapped),
        ReplaceValue(Original, metadata=Swapped, source=Deeper.source),
        ReplaceValue(Original, brep=Deeper.brep),
        ReplaceValue(Original, bodies=Deeper.bodies),
    ):
        RefusePocket(Changed)


# original lengths must survive separately from the changed sizes when an edit has discarded the native archive
def TestPocketSeal() -> None:
    Original = ReadPocketEdit("SdkPocketA", True, True)
    Edited = EditPartSizes(Original, {Original.parameters[-1].id: 8.25})
    Forged = ReplaceValue(Edited.source, sha256="0" * 64)
    RefusePocket(ReplaceValue(Edited, source=Forged))
    Current = {Driver.id: Driver.value.value for Driver in Edited.parameters}
    assert Current != Edited.metadata[KPartSizes]
    for Field in (KPocketMetres, KPartSizes):
        Partial = dict(Edited.metadata)
        del Partial[Field]
        RefusePocket(ReplaceValue(Edited, metadata=Partial))
    RefusePocket(
        ReplaceValue(Edited, metadata={**Edited.metadata, KPartSizes: Current})
    )
    Metres = CastValue(Mapping[str, object], Edited.metadata[KPocketMetres])
    Depth = Metres["cut_depth"]
    assert Depth == Original.parameters[-1].attributes["native_value"] and isinstance(
        Depth, float
    )
    Changed = {**Metres, "cut_depth": NextFloat(Depth, Infinity)}
    RefusePocket(
        ReplaceValue(Edited, metadata={**Edited.metadata, KPocketMetres: Changed})
    )
