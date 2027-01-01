from hashlib import sha256 as CalcSha
from io import BytesIO

from convert import convert as ConvertFile, open_document as OpenDocument
from convert.adapters.base.WriteOptions import WriteOptions
from convert.api.PreviewPart import PreviewPart
from convert.Commands.Qualified.PartGeometry import PartGeometry
from interchange.document.Models.DocumentModel import CadDocument


# preview must work from the exported design alone once the native archive and receipt are gone
def ReadEditable(Payload: bytes, Options: WriteOptions) -> CadDocument:
    Output = BytesIO()
    Result = ConvertFile(
        Payload,
        Output,
        source_format="solidworks.sldprt",
        destination_format="interchange.json",
        allow_carrier=False,
        write_values=Options.values,
    )
    assert not Result.dropped and b"$bytes" not in Output.getvalue()
    Document = OpenDocument(Output.getvalue(), source_format="interchange.json")
    assert Document.source.sha256 == CalcSha(Payload).hexdigest()
    return Document


# a separate geometry result must preserve the editable graph and keep every solid with its original owner
def ReadPreview(Document: CadDocument) -> PartGeometry:
    Before = Document.to_json()
    Preview = PreviewPart(Document)
    assert Document.to_json() == Before and Document.brep is None
    Owners = frozenset(Entry.id for Entry in Document.bodies)
    assert Preview.Model.validate(Owners) == ()
    assert len(Preview.Model.bodies) == len(Owners)
    assert {Entry.design_body_id for Entry in Preview.Model.bodies} == Owners
    for Original, Solid in zip(Document.bodies, Preview.Bodies, strict=True):
        assert Original.id == Solid.id and Original.name == Solid.name
        assert Original.final_feature_id == Solid.final_feature_id
        Summary = Solid.topology
        assert Summary.valid is True and Summary.solid_count == 1
        assert Summary.volume is not None and Summary.volume > 0
        assert Summary.surface_area is not None and Summary.surface_area > 0
        assert Summary.bounding_box is not None
        assert "solidworks.body_centroid_mm" in Solid.attributes
    return Preview
