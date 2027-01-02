from pathlib import Path as FilePath

from pytest import mark as TestMark, raises as ExpectError

from convert import open_document as OpenDocument
from interchange.document.Models.DocumentModel import CadDocument
from tests.Convert.Solidworks.Assembly.MateSources.CheckPartial import CheckPartial
from tests.Convert.Solidworks.Assembly.MateSources.StageFailure import StageFailure
from tests.Convert.Solidworks.Assembly.NestedInputs import KPinList, StageNested
from tests.Convert.Solidworks.Assembly.NestedMateTests import ReadNested


# missing external parts must not prevent a linked child from contributing the same mates as a deferred read
def TestLinkedChild(TmpPath: FilePath) -> None:
    Source = StageNested(TmpPath, "original")
    Baseline = ReadNested(Source, True).assembly
    assert Baseline is not None and not Baseline.documents
    Linked = OpenDocument(
        Source, include_brep=False, include_tessellation=False, strict=False
    )
    Exported = Linked.to_json()
    for Staged in TmpPath.glob("*.SLDASM"):
        Staged.unlink()
    for Document in (Linked, CadDocument.from_json(Exported)):
        Assembly = Document.assembly
        assert Assembly is not None and not Document.validate()
        assert Assembly.mates == Baseline.mates and len(Assembly.mates) == 124
        assert (
            Assembly.mate_entities == Baseline.mate_entities
            and len(Assembly.mate_entities) == 288
        )
        (Child,) = Assembly.documents
        assert Child.document.source.sha256 == KPinList[1][1]
        Nested = Child.document.assembly
        assert (
            Nested is not None
            and len(Nested.mates) == 3
            and len(Nested.mate_entities) == 6
        )


# deferring component loading must not change the acceptance of the child as a mate source
@TestMark.parametrize("Contrast", ("missing", "truncated", "configuration"))
def TestSourceLoss(TmpPath: FilePath, Contrast: str) -> None:
    Source = StageNested(TmpPath, "original")
    Baseline = ReadNested(Source, True).assembly
    assert Baseline is not None and not Baseline.documents
    assert len(Baseline.mates) == 124 and len(Baseline.mate_entities) == 288
    StageFailure(Source, Contrast)
    with ExpectError(ValueError):
        _ = ReadNested(Source, True)
    with ExpectError(ValueError):
        _ = OpenDocument(Source, include_brep=False, include_tessellation=False)
    Deferred = ReadNested(Source, False)
    Linked = OpenDocument(
        Source, include_brep=False, include_tessellation=False, strict=False
    )
    for Staged in TmpPath.glob("*.SLDASM"):
        Staged.unlink()
    for Resolve, Result in ((False, Deferred), (True, Linked)):
        CheckPartial(Result, Baseline, Resolve, Contrast)
        Restored = CadDocument.from_json(Result.to_json())
        CheckPartial(Restored, Baseline, Resolve, Contrast)
