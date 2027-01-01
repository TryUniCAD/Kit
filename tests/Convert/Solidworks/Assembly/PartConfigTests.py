from pathlib import Path as FilePath

from pytest import mark as TestMark, raises as ExpectError

from convert import open_document as OpenDocument
from interchange.document.Models.DocumentModel import CadDocument
from tests.Convert.Solidworks.Assembly.AssemblySelections import SelectParts


# each definition must retain the selected document and its bodies through a source free neutral replay
@TestMark.parametrize(
    ("Copies", "Embedded", "Count"),
    ((False, False, 1), (False, True, 2), (True, False, 2)),
)
def TestPartLinks(TmpPath: FilePath, Copies: bool, Embedded: bool, Count: int) -> None:
    Names = ("modeled default", "Variant" if Embedded else "modeled default")
    Source = SelectParts(TmpPath, Names, Copies=Copies, Embedded=Embedded)
    Original = OpenDocument(Source, include_brep=False, include_tessellation=False)
    Encoded = Original.to_json()
    Source.unlink()
    (TmpPath / "Shared.SLDPRT").unlink()
    if Copies:
        (TmpPath / "Other.SLDPRT").unlink()
    Replay = CadDocument.from_json(Encoded)
    assert Replay == Original and Replay.validate() == ()
    Assembly = Replay.assembly
    assert Assembly is not None
    Documents = {Entry.id: Entry.document for Entry in Assembly.documents}
    assert len(Documents) == len(Assembly.documents) == Count
    assert len({Entry.source.sha256 for Entry in Documents.values()}) == 1
    Parts = tuple(
        Entry
        for Entry in Assembly.definitions
        if Entry.id != Assembly.root_definition_id
    )
    assert tuple(Entry.configuration_name for Entry in Parts) == Names
    assert {Entry.document_id for Entry in Parts} == set(Documents)
    for PartValue in Parts:
        Child = Documents[PartValue.document_id]
        assert PartValue.attributes["source_resolved"] is True
        assert PartValue.source_sha256 == Child.source.sha256
        assert PartValue.source_path == Child.source.path
        assert PartValue.body_ids == tuple(Entry.id for Entry in Child.bodies)
        assert tuple(Entry.name for Entry in Child.configurations if Entry.active) == (
            PartValue.configuration_name,
        )


# neither definition order nor cached meshes may turn a failed configuration read into a resolved link
@TestMark.parametrize("First", (True, False))
def TestAbsentPart(TmpPath: FilePath, First: bool) -> None:
    Names = ("Missing", "modeled default") if First else ("modeled default", "Missing")
    Source = SelectParts(TmpPath, Names)
    with ExpectError(ValueError, match="configuration 'Missing' is unavailable"):
        _ = OpenDocument(Source, include_brep=False)
    Document = OpenDocument(Source, include_brep=False, strict=False)
    Assembly = Document.assembly
    assert Assembly is not None and Document.validate() == ()
    (Child,) = Assembly.documents
    (Failed,) = (
        PartValue
        for PartValue in Assembly.definitions
        if PartValue.configuration_name == "Missing"
    )
    (Valid,) = (
        PartValue
        for PartValue in Assembly.definitions
        if PartValue.document_id == Child.id
    )
    assert not Failed.document_id and not Failed.body_ids and not Failed.source_sha256
    assert Failed.attributes["source_resolved"] is False
    assert (
        Valid.attributes["source_resolved"] is True
        and Valid.configuration_name == "modeled default"
    )
    assert Valid.body_ids == ("sldprt:body:1",)
    (Issue,) = (
        ItemValue
        for ItemValue in Document.diagnostics
        if ItemValue.code == "sldasm.component_decode_failed"
    )
    assert Issue.attributes["native_definition_ids"] == (
        Failed.attributes["native_object_id"],
    )
