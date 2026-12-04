from hashlib import sha256 as ShaTwoFiveSix

from pytest import mark as TestMark

from convert.api import open_document as OpenDocument
from interchange.document.Models.DocumentModel import CadDocument
from interchange.Features.Planes.FeatureOffsetPlane import OffsetPlane
from tests.Convert.Api.ApiTestPaths import KRootPath


# committed principal plane controls keep their complete ordinary sketch documents outside the offset refinement
@TestMark.parametrize(
    "Suffix",
    (
        "baseline-a",
        "baseline-b",
        "edit-width_mm-41",
        "edit-height_mm-23",
        "units-inch",
        "plane-yz",
    ),
)
@TestMark.parametrize("IncludeBrep", (False, True))
def TestPlaneReader(Suffix: str, IncludeBrep: bool) -> None:
    Source = (
        KRootPath
        / "re/automation/PairedCaptures/P01/solidworks-75b9308cf13e"
        / f"P01-solidworks-{Suffix}.SLDPRT"
    )
    Original = Source.read_bytes()
    Document = OpenDocument(
        Source, strict=True, include_brep=IncludeBrep, include_tessellation=False
    )
    Repeated = OpenDocument(
        Source, strict=True, include_brep=IncludeBrep, include_tessellation=False
    )
    assert Document.to_json() == Repeated.to_json()
    assert CadDocument.from_json(Document.to_json()) == Document
    assert not any(
        isinstance(Value.definition, OffsetPlane) for Value in Document.feature_timeline
    )
    assert "solidworks.offset_plane_source_intent" not in Document.metadata
    assert len(Document.sketches) == 1 and len(Document.parameters) == 2
    assert Document.metadata["solidworks_source_bytes"] == Original
    assert Source.read_bytes() == Original
    assert ShaTwoFiveSix(Original).hexdigest() == Document.source.sha256
