from pathlib import Path as FilePath

from pytest import raises as ExpectError

from convert import open_document as OpenDocument
from convert.adapters.solidworks.Container.Container import SldprtFormatError
from interchange.document.Models.DocumentModel import AssemblyData, CadDocument
from tests.Convert.Solidworks.Assembly.MateSources.CheckPartial import CheckPartial
from tests.Convert.Solidworks.Assembly.MateSources.StageAlias import StageAlias
from tests.Convert.Solidworks.Assembly.NestedInputs import KPinList, StageNested
from tests.Convert.Solidworks.Assembly.NestedMateTests import ReadNested


# the first added reference must resolve unambiguously before a sibling can invalidate that exact path
def ReadAlias(Source: FilePath, Baseline: AssemblyData) -> str:
    Segment = StageAlias(Source, Baseline, 1)
    Accepted = ReadNested(Source, True).assembly
    assert Accepted is not None
    assert len(Accepted.mates) == 124 and len(Accepted.mate_entities) == 288
    (Changed,) = (
        Entry
        for Entry in Accepted.mate_entities
        if Entry.attributes["component_path"] == Segment
    )
    assert Changed.owner_definition_id != Accepted.root_definition_id
    (Target,) = Changed.instance_path
    assert Target not in {Entry.id for Entry in Baseline.instances}
    Second = StageAlias(Source, Baseline, 2)
    assert Second == Segment
    return f"mate component path segment {Segment!r} has 2 hierarchy mappings"


# losing a child late must retain the same root records and payloads as reading the parent alone
def AssertRetained(
    Document: CadDocument,
    Parent: CadDocument,
    Baseline: AssemblyData,
    Linked: bool,
    Message: str,
) -> None:
    CheckPartial(Document, Baseline, Linked, "ambiguous")
    Assembly = Document.assembly
    Expected = Parent.assembly
    assert Assembly is not None and Expected is not None
    assert Assembly.mates == Expected.mates
    assert Assembly.mate_entities == Expected.mate_entities
    assert Assembly.mate_groups == Expected.mate_groups
    assert Assembly.mate_groups == tuple(
        Entry
        for Entry in Baseline.mate_groups
        if Entry.owner_definition_id == Baseline.root_definition_id
    )
    assert Document.brep_payloads == Parent.brep_payloads
    assert (
        Assembly.attributes["flattened_mate_occurrences"]
        == Expected.attributes["flattened_mate_occurrences"]
    )
    assert Assembly.attributes["flattened_mate_occurrence_count"] == 121
    assert Document.metadata["assembly_mate_count"] == 121
    assert Document.metadata["assembly_flattened_mate_count"] == 121
    (Failure,) = (
        Entry
        for Entry in Document.diagnostics
        if Entry.code == "sldasm.nested_mates_unmapped"
    )
    Owner = next(
        Entry.owner_definition_id
        for Entry in Baseline.mates
        if Entry.owner_definition_id != Baseline.root_definition_id
    )
    Nested = Baseline.definition(Owner)
    assert KPinList[1][0] in Failure.message
    assert (
        Failure.attributes["native_definition_id"]
        == Nested.attributes["native_object_id"]
    )
    assert Failure.attributes["configuration"] == Nested.configuration_name
    assert any(Entry.message.endswith(Message) for Entry in Document.diagnostics)


# partial recovery must isolate the failing child whether opened directly for mates or as a linked document
def TestMateAlias(TmpPath: FilePath) -> None:
    Source = StageNested(TmpPath, "original")
    Baseline = ReadNested(Source, True).assembly
    assert Baseline is not None
    Message = ReadAlias(Source, Baseline)
    with ExpectError(SldprtFormatError) as Failure:
        _ = ReadNested(Source, True)
    assert str(Failure.value) == Message
    Deferred = ReadNested(Source, False)
    Linked = OpenDocument(
        Source, include_brep=False, include_tessellation=False, strict=False
    )
    Source.with_name(KPinList[1][0]).unlink()
    Parent = ReadNested(Source, False)
    Source.unlink()
    for Resolve, Result in ((False, Deferred), (True, Linked)):
        for Document in (Result, CadDocument.from_json(Result.to_json())):
            AssertRetained(Document, Parent, Baseline, Resolve, Message)
