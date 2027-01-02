from pathlib import Path as FilePath

from pytest import mark as TestMark

from convert import open_document as OpenDocument
from convert.api.EditRingPart import EditRingPart, PreviewRing, ProjectRing, RestoreRing
from convert.Commands.Qualified.ProjectPartJson import KPartEpoch, KPartLocator
from convert.Commands.Qualified.Ring.RingProjection import KRingLengths
from interchange.document.Models.DocumentModel import CadDocument
from tests.Convert.Solidworks.RingEdits.EditableRing import (
    AssertNeutral,
    AssertPreview,
    KCenter,
    KEdited,
    KOriginal,
    ReadRing,
)
from tests.Convert.Solidworks.RingRead.RingReadTests import RingBytes


# a relocated input must retain its visible path and the separate native locator through edits and exact restoration
@TestMark.parametrize("IncludeBrep", (False, True))
def TestRingChange(TmpPath: FilePath, IncludeBrep: bool) -> None:
    Payload = RingBytes(KCenter, KOriginal)
    Local = TmpPath / "Relocated.SLDPRT"
    _ = Local.write_bytes(Payload)
    Source = OpenDocument(Local, include_brep=IncludeBrep)
    Original = Source.to_json()
    assert Source.metadata["solidworks_source_bytes"] == Payload
    Baseline = ProjectRing(CadDocument.from_json(Original))
    AssertNeutral(Source, Baseline, KOriginal)
    assert Baseline.metadata[KPartLocator] == r"C:\KitSdkCandidates\Ring.SLDPRT"
    assert Baseline.metadata[KPartEpoch] == 1795164617
    assert Baseline.metadata[KRingLengths] == {
        Driver.id: Driver.value.value for Driver in Source.parameters
    }
    AssertPreview(PreviewRing(Source), KOriginal)
    Owners = {Driver.name: Driver.id for Driver in Source.parameters}
    Updates: dict[str, float] = {
        Owners["InnerRadius"]: KEdited[0],
        Owners["OuterRadius"]: 15,
        Owners["D1"]: KEdited[2],
    }
    Edited = EditRingPart(Source, Updates)
    Reloaded = CadDocument.from_json(Edited.to_json())
    AssertNeutral(Source, Reloaded, KEdited)
    assert Reloaded.metadata == Baseline.metadata
    assert EditRingPart(Baseline, dict(reversed(Updates.items()))) == Reloaded
    AssertPreview(PreviewRing(Reloaded), KEdited)
    Restored = RestoreRing(Reloaded)
    assert Restored.to_json() == Baseline.to_json()
    AssertPreview(PreviewRing(Restored), KOriginal)
    assert Source.to_json() == Original and Edited.to_json() == Reloaded.to_json()


# consecutive edits after serialization must preserve the untouched drivers and the earliest baseline
def TestRingSteps() -> None:
    Source = ReadRing()
    Baseline = ProjectRing(Source)
    Owners = {Driver.name: Driver.id for Driver in Baseline.parameters}
    Deeper = EditRingPart(Baseline, {Owners["D1"]: 18.25})
    assert Deeper.sketches == Baseline.sketches
    AssertNeutral(Source, Deeper, (4.0, 9.0, 18.25))
    Changed = EditRingPart(
        CadDocument.from_json(Deeper.to_json()), {Owners["OuterRadius"]: 12.125}
    )
    assert Changed.feature_timeline == Deeper.feature_timeline
    AssertNeutral(Source, Changed, (4.0, 12.125, 18.25))
    Narrow = EditRingPart(Changed, {Owners["InnerRadius"]: 2.5})
    AssertPreview(PreviewRing(Narrow), (2.5, 12.125, 18.25))
    assert RestoreRing(Narrow).to_json() == Baseline.to_json()
