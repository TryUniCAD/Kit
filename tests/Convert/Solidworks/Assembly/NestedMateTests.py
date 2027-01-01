from pathlib import Path as FilePath

from pytest import mark as TestMark, raises as ExpectError

from convert.adapters.base.ReadOptions import ReadOptions
from convert.adapters.solidworks.Container.Container import SldprtFormatError
from convert.adapters.solidworks.Core.Adapter import SldprtAdapter
from interchange import CadDocument
from tests.Convert.Solidworks.Assembly.NestedInputs import StageNested


# the root must resolve sibling mate sources independently of part hydration or display caches
def ReadNested(Source: FilePath, Strict: bool) -> CadDocument:
    Options = ReadOptions(
        strict=Strict,
        include_brep=False,
        include_tessellation=False,
        values={"resolve_components": False, "discover_companions": False},
    )
    return SldprtAdapter().read(Source, Options)


# changing filenames must leave every nested entity on its original occurrence after json reconstruction
def TestNestedMates(TmpPath: FilePath) -> None:
    Baseline = ReadNested(StageNested(TmpPath, "original"), True).assembly
    assert Baseline is not None
    assert len(Baseline.mates) == 124 and len(Baseline.mate_entities) == 288
    Changed = ReadNested(StageNested(TmpPath, "shared"), True)
    assert Changed.validate() == ()
    Exported = Changed.to_json()
    for Source in TmpPath.glob("*.SLDASM"):
        Source.unlink()
    Restored = CadDocument.from_json(Exported)
    assert Restored.validate() == ()
    for Assembly in (Changed.assembly, Restored.assembly):
        assert Assembly is not None
        assert len(Assembly.definitions) == 13 and len(Assembly.instances) == 113
        assert Assembly.mates == Baseline.mates
        assert Assembly.mate_entities == Baseline.mate_entities


# ambiguous or contradictory links must not publish the three nested mates under guessed owners
@TestMark.parametrize("Contrast", ("conflict", "ambiguous", "case"))
def TestMissingLink(TmpPath: FilePath, Contrast: str) -> None:
    Source = StageNested(TmpPath, Contrast)
    with ExpectError(SldprtFormatError, match="nested .*mapping"):
        _ = ReadNested(Source, True)
    Partial = ReadNested(Source, False)
    assert Partial.validate() == ()
    assert any(
        Entry.code == "sldasm.nested_mates_unmapped" for Entry in Partial.diagnostics
    )
    assert Partial.assembly is not None
    assert len(Partial.assembly.mates) == 121
    assert len(Partial.assembly.mate_entities) == 282
