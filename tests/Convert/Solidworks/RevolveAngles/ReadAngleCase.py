from hashlib import sha256 as CalcSha

from convert import open_document as OpenDocument
from interchange.document.Models.DocumentModel import CadDocument
from tests.Convert.Solidworks.RevolveSolids.MakeRevPayload import MakeRevPayload


# the editor must authenticate the actual archive even when the caller initially skipped solid geometry
def ReadAngleCase(Plane: str, Quick: bool, Geometry: bool) -> CadDocument:
    _, Payload = MakeRevPayload(Plane, Quick)
    Document = OpenDocument(
        Payload, source_format="solidworks.sldprt", include_brep=Geometry
    )
    assert (Document.brep is not None) is Geometry
    assert Document.metadata["solidworks_source_bytes"] == Payload
    assert Document.source.sha256 == CalcSha(Payload).hexdigest()
    return Document
