# SPDX-License-Identifier: LicenseRef-PolyForm-Strict-1.0.0
# SPDX-FileCopyrightText: Copyright (c) 2026 Odin Glynn-Martin, Stephen Harcourt, James Harcourt
#
# This SPDX license identifier and copyright notice must not be
# removed, altered, or obscured. Doing so is a material breach of
# the PolyForm Strict License 1.0.0 and voids all licenses granted
# to you under it immediately and permanently.

from pytest import mark as TestMark

from convert.api.ApiOpen import OpenDocument
from convert.adapters.solidworks.Container.Format import KPartFormatId
from interchange.document.Models.DocumentModel import CadDocument
from interchange.serialization.JsonCodec import DumpJson, LoadJson
from tests.Convert.Solidworks.Core.CircleOnly.AssertCircle import AssertCircle
from tests.Convert.Solidworks.Core.CircleOnly.Samples import (
    KCases,
    ReadCircleInput,
    ReadUnitSystem,
)


# both normal geometry modes must expose the same complete standalone editing semantics
@TestMark.parametrize(("CaseName", "Radius", "PlaneId", "DisplayUnit"), KCases)
@TestMark.parametrize("IncludeBrep", (False, True))
@TestMark.parametrize("StrictMode", (False, True))
def CheckCircleOnly(
    CaseName: str,
    Radius: float,
    PlaneId: int,
    DisplayUnit: str,
    IncludeBrep: bool,
    StrictMode: bool,
) -> None:
    SourceBytes = ReadCircleInput(CaseName)
    Document = OpenDocument(
        SourceBytes,
        SourceFormat=KPartFormatId,
        IncludeBrep=IncludeBrep,
        IncludeTess=False,
        StrictMode=StrictMode,
    )
    AssertCircle(Document, Radius, PlaneId, DisplayUnit)
    AssertTimeline(Document)
    assert Document.units == "mm"
    assert Document.metadata["source_display_unit_system"] == ReadUnitSystem(CaseName)
    assert Document.metadata["source_display_decimal_places"] == 2
    assert LoadJson(DumpJson(Document)) == Document
    assert ReadCircleInput(CaseName) == SourceBytes


# the retained native feature roster fixes where the environment children appear
def AssertTimeline(Document: CadDocument) -> None:
    RowValues = Document.feature_timeline
    Names = [StepValue.name for StepValue in RowValues]
    Anchor = Names.index("Markups")
    assert Names[Anchor - 5 : Anchor] == [
        "Lights and Cameras",
        "Ambient",
        "Directional1",
        "Directional2",
        "Directional3",
    ]
    assert all(StepValue.order == Order for Order, StepValue in enumerate(RowValues))
    Source = RowValues[Anchor - 5].provenance
    assert Source is not None
    assert [SpanValue.record_kind for SpanValue in Source.spans] == [
        "scene-node-name",
        "scene-folder-alias",
    ]
    assert all(
        StepValue.attributes.get("native_object_id") != 19 for StepValue in RowValues
    )
    assert Document.metadata["solidworks.keyword_only_exploded_views"] == {
        "id": "19",
        "Name": "",
        "Type": "Exploded Views",
    }
