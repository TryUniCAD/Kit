from dataclasses import replace as ReplaceValue

from pytest import mark as TestMark

from convert import open_document as OpenDocument
from interchange import CadDocument, frozen_mapping as FreezeMapping
from tests.Convert.Solidworks.Assembly.MeshOwners.MakeMixedPath import MakeMixedPath
from tests.Convert.Solidworks.Assembly.MeshOwners.MeshCamInputs import ReadCamSource


# a historical path must not give a nested part the faces of a differently owned local alias
@TestMark.parametrize("Contrast", ("same", "distinct", "plain", "numbered"))
@TestMark.parametrize("Historical", (False, True))
def TestMixedLabel(Contrast: str, Historical: bool) -> None:
    Source, Baseline = ReadCamSource()
    First, Second = Baseline.meshes
    Payload, Changed = MakeMixedPath(Source, Second, Contrast, Historical)
    Document = OpenDocument(
        Payload, source_format="solidworks.sldasm", include_brep=False, strict=False
    )
    Assembly = Document.assembly
    assert Assembly is not None and not Assembly.documents
    Parent, Mixed = Assembly.children(Assembly.root_definition_id)[2:]
    (Child,) = Assembly.children(Parent.definition_id)
    assert (Mixed.definition_id == Child.definition_id) == (Contrast == "same")
    assert Parent.name == "A-1" and Child.name == "B-1"
    Missing = Historical and Contrast in ("plain", "numbered")
    Updated = ReplaceValue(
        Second,
        attributes=FreezeMapping({**Second.attributes, "occurrence_path": Changed}),
    )
    assert Document.meshes == ((First,) if Missing else (First, Updated))
    Target = Assembly.definition(Child.definition_id)
    assert Target.mesh_ids == (() if Missing else (Second.id,))
    assert Document.validate() == ()
    assert CadDocument.from_json(Document.to_json()) == Document
