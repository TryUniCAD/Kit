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
from tests.Convert.Solidworks.Core.CircleOnly.Samples import KCases, ReadCircleInput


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
    assert LoadJson(DumpJson(Document)) == Document
    assert ReadCircleInput(CaseName) == SourceBytes


# the retained native feature roster places the environment children before the Markups folder
def AssertTimeline(Document: CadDocument) -> None:
    Rows = Document.feature_timeline
    Names = [Step.name for Step in Rows]
    Anchor = Names.index("Markups")
    assert Names[Anchor - 5 : Anchor] == [
        "Lights and Cameras",
        "Ambient",
        "Directional1",
        "Directional2",
        "Directional3",
    ]
    assert all(Step.order == Order for Order, Step in enumerate(Rows))
    Source = Rows[Anchor - 5].provenance
    assert Source is not None
    assert [Span.record_kind for Span in Source.spans] == [
        "scene-node-name",
        "scene-folder-alias",
    ]
    assert all(Step.attributes.get("native_object_id") != 19 for Step in Rows)
    assert Document.metadata["solidworks.keyword_only_exploded_views"] == {
        "id": "19",
        "Name": "",
        "Type": "Exploded Views",
    }
