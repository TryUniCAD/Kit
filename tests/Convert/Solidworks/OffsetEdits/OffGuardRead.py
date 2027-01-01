from io import BytesIO

from convert import open_document as OpenDocument
from convert.adapters.solidworks.Core.Adapter import KSourceBytesKey
from convert.adapters.solidworks.Core.Preparation.OffsetPlane.PrepareOffPart import (
    PrepareOffPart,
)
from interchange.document.Models.DocumentModel import CadDocument
from tests.Convert.Solidworks.SharedOffset.ReadOffsetCase import ReadOffsetCase


# refusals must start from a real archive so discarded source evidence cannot hide stale geometry
def OffGuardRead(Label: str, Geometry: bool) -> CadDocument:
    Source, Epoch, Options = ReadOffsetCase(Label, Quick=True)
    Payload = PrepareOffPart(Source, BytesIO(), Epoch, Options).BytesValue
    Document = OpenDocument(
        Payload, source_format="solidworks.sldprt", include_brep=Geometry
    )
    assert (Document.brep is not None) is Geometry
    assert Document.metadata[KSourceBytesKey] == Payload
    return Document
