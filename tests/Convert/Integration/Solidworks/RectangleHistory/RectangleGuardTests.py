from hashlib import sha256 as HashBytes

from pytest import mark as TestMark

from convert import open_document as OpenDocument
from tests.Convert.Api.ApiTestPaths import KRootPath
from tests.Convert.Integration.Solidworks.RectangleHistory.RectangleDamage import (
    DamageRectangle,
)

# the published native sketch and solid exercise incompatible body histories independently
KSketchFile = (
    KRootPath
    / "re/automation/PairedCaptures/P01/solidworks-75b9308cf13e/P01-solidworks-baseline-a.SLDPRT"
)

# the independent solid supplies actual topology and an additional authored operation
KBossFile = (
    KRootPath
    / "re/automation/PairedCaptures/P03/solidworks-db1390476325/P03-solidworks-baseline-a.SLDPRT"
)


# decoded solids and unknown or extra modeling owners must not gain the new semantic empty roster
@TestMark.parametrize("Scenario", ("body", "history", "unknown_owner"))
@TestMark.parametrize("IncludeBrep", (False, True))
def TestRectGuard(Scenario: str, IncludeBrep: bool) -> None:
    Original = KSketchFile.read_bytes()
    Candidate = DamageRectangle(Original, KBossFile, Scenario)
    Document = OpenDocument(
        Candidate,
        source_format="solidworks.sldprt",
        strict=False,
        include_brep=IncludeBrep,
        include_tessellation=False,
    )
    assert len(Document.bodies) == 1
    assert not any(
        Value.code == "sldprt.rectangle_partition_unqualified"
        for Value in Document.diagnostics
    )
    assert Document.source.sha256 == HashBytes(Candidate).hexdigest()
    assert Document.metadata["solidworks_source_bytes"] == Candidate
    assert KSketchFile.read_bytes() == Original


# an empty design history alone cannot qualify incomplete partition state
@TestMark.parametrize("Scenario", ("unowned_tail", "missing_history"))
@TestMark.parametrize("IncludeBrep", (False, True))
def TestUnknownPart(Scenario: str, IncludeBrep: bool) -> None:
    Candidate = DamageRectangle(KSketchFile.read_bytes(), KBossFile, Scenario)
    Document = OpenDocument(
        Candidate,
        source_format="solidworks.sldprt",
        strict=False,
        include_brep=IncludeBrep,
        include_tessellation=False,
    )
    assert not Document.bodies and Document.brep is None
    assert any(
        Value.code == "sldprt.rectangle_partition_unqualified"
        for Value in Document.diagnostics
    )
    assert Document.metadata["solidworks_source_bytes"] == Candidate


# an unaccounted owner or contradictory origin datum invalidates the standalone dependency proof
@TestMark.parametrize("Scenario", ("extra_owner", "origin_support"))
@TestMark.parametrize("IncludeBrep", (False, True))
def TestOriginGuard(Scenario: str, IncludeBrep: bool) -> None:
    Candidate = DamageRectangle(KSketchFile.read_bytes(), KBossFile, Scenario)
    Document = OpenDocument(
        Candidate,
        source_format="solidworks.sldprt",
        strict=False,
        include_brep=IncludeBrep,
        include_tessellation=False,
    )
    (Sketch,) = Document.sketches
    Timeline = Document.feature_timeline
    (Origin,) = (Value for Value in Timeline if Value.name == "Origin")
    (Profile,) = (Value for Value in Timeline if Value.sketch_id == Sketch.id)
    assert not Origin.input_feature_ids
    assert Origin.id not in Profile.input_feature_ids
    assert Origin.provenance is not None
    assert "native_profile_state" not in Origin.provenance.attributes
    assert not any(
        SpanValue.record_kind in ("origin-support-reference", "origin-profile-state")
        for SpanValue in Origin.provenance.spans
    )
    assert Profile.provenance is not None
    assert not any(
        SpanValue.record_kind == "sketch-origin-coincidence"
        for SpanValue in Profile.provenance.spans
    )
    assert Document.metadata["solidworks_source_bytes"] == Candidate
