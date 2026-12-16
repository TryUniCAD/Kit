# SPDX-License-Identifier: LicenseRef-PolyForm-Strict-1.0.0
# SPDX-FileCopyrightText: Copyright (c) 2026 Odin Glynn-Martin, Stephen Harcourt, James Harcourt
#
# This SPDX license identifier and copyright notice must not be
# removed, altered, or obscured. Doing so is a material breach of
# the PolyForm Strict License 1.0.0 and voids all licenses granted
# to you under it immediately and permanently.

from hashlib import sha256 as HashBytes
from json import loads as ReadJson
from math import isclose as IsClose

from pytest import mark as TestMark

from convert.adapters.solidworks.Container.Container import BuildSldprt, SldprtArchive
from convert.adapters.solidworks.Container.Format import KPartFormatId
from convert.api.ApiOpen import OpenDocument
from interchange.geometry.Models.GeometryCurves import CircleGeometry
from tests.Convert.Solidworks.Core.CircleOnly.AssertCircle import AssertCircle
from tests.Convert.Solidworks.Core.CircleOnly.Samples import KRepoRoot

# reader regression must compare an original saved archive to an independent native observation
KPrecisionCohort = KRepoRoot / "re/automation/Acceptance/CircleDiameterPrecision"


# public projection requires corroboration from the rounded display before binding the owned geometry
@TestMark.parametrize(
    ("FixtureName", "ReceiptName", "DisplayText", "ConflictingText"),
    (
        ("EditedCircle", "Observation", "167.08", False),
        ("EditedCircle", "Observation", "167.08", True),
        ("HeldoutCircle", "HeldoutObservation", "138.57", False),
    ),
)
def CheckCirclePrecision(
    FixtureName: str, ReceiptName: str, DisplayText: str, ConflictingText: bool
) -> None:
    Evidence = ReadJson((KPrecisionCohort / f"{ReceiptName}.json").read_bytes())
    Source = (KPrecisionCohort / f"{FixtureName}.SLDPRT").read_bytes()
    assert HashBytes(Source).hexdigest() == Evidence["sha256"]
    if ConflictingText:
        Streams = SldprtArchive.from_bytes(Source).streams
        KeyValue = "swXmlContents/KeyWords"
        assert Streams[KeyValue].count(b"167.08") == 1
        Streams[KeyValue] = Streams[KeyValue].replace(b"167.08", b"167.09")
        Source = BuildSldprt(Streams, Template=Source)
    Document = OpenDocument(
        Source,
        SourceFormat=KPartFormatId,
        IncludeBrep=False,
        IncludeTess=False,
        StrictMode=True,
    )
    if ConflictingText:
        (SketchValue,) = Document.sketches
        (Diameter,) = Document.parameters
        assert "native_profile_state" not in SketchValue.attributes
        assert Diameter.attributes["native_role"] == "unresolved"
        assert not any(
            Relation.kind == "coincident" for Relation in SketchValue.constraints
        )
        return
    Reopened = Evidence["fresh_reopen"]
    (SketchValue,) = Document.sketches
    Circle = SketchValue.entities[0].geometry
    assert isinstance(Circle, CircleGeometry)
    assert IsClose(Circle.radius, Reopened["radius_mm"], rel_tol=0, abs_tol=1e-10)
    AssertCircle(Document, Circle.radius, 2, "mm")
    (Diameter,) = Document.parameters
    assert isinstance(Diameter.value.value, (float, int))
    assert IsClose(
        Diameter.value.value, Reopened["diameter_m"] * 1000, rel_tol=0, abs_tol=1e-10
    )
    assert Diameter.attributes["source_text"] == f"<MOD-DIAM>{DisplayText}"
    assert Diameter.attributes["native_role"] == "driving"
