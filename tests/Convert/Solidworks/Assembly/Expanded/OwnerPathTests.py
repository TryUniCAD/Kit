from pathlib import Path as FilePath

from pytest import mark as TestMark

from interchange.document.Models.DocumentModel import CadDocument
from tests.Convert.Solidworks.Assembly.Expanded.CheckBranches import CheckBranches
from tests.Convert.Solidworks.Assembly.Expanded.CheckMatePaths import CheckMatePaths
from tests.Convert.Solidworks.Assembly.Expanded.ExtendRoots import ExtendRoots
from tests.Convert.Solidworks.Assembly.NestedInputs import StageNested
from tests.Convert.Solidworks.Assembly.NestedMateTests import ReadNested


# neither a numbered alias nor an embedded separator may redirect an occurrence to its sibling
@TestMark.parametrize("Labels", (("Alias", "Alias-1"), ("Probe", "Probe@Left")))
def TestOwnerPaths(TmpPath: FilePath, Labels: tuple[str, str]) -> None:
    Source = StageNested(TmpPath, "original")
    Baseline = ReadNested(Source, True).assembly
    assert Baseline is not None
    assert len(Baseline.mates) == 124 and len(Baseline.mate_entities) == 288
    ExtendRoots(Source, Labels)
    Changed = ReadNested(Source, True)
    Exported = Changed.to_json()
    for Staged in TmpPath.glob("*.SLDASM"):
        Staged.unlink()
    for Document in (Changed, CadDocument.from_json(Exported)):
        assert Document.validate() == ()
        Assembly = Document.assembly
        assert Assembly is not None and len(Assembly.definitions) == 13
        assert len(Assembly.instances) == 115
        assert Assembly.mates == Baseline.mates
        assert Assembly.mate_entities == Baseline.mate_entities
        CheckBranches(Baseline, Assembly, Labels)
        CheckMatePaths(Baseline, Assembly)
