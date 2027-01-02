from hashlib import sha256 as CalcSha
from io import BytesIO

from convert import open_document as OpenDocument
from convert.adapters.solidworks.Core.Preparation.OffsetPlane.PrepareOffPart import (
    PrepareOffPart,
)
from interchange.document.Models.DocumentModel import CadDocument
from tests.Convert.Solidworks.SharedOffset.ReadOffsetCase import ReadOffsetCase


# both read modes must identify the same generated part even when the authored offset uses metres
def ReadOffEdit(Label: str, Quick: bool, Geometry: bool) -> CadDocument:
    Source, Epoch, Options = ReadOffsetCase(Label, Quick)
    if Label.endswith("Flip"):
        assert Source.parameters[0].value.unit == "m"
    Payload = PrepareOffPart(Source, BytesIO(), Epoch, Options).BytesValue
    Original = OpenDocument(
        Payload, source_format="solidworks.sldprt", include_brep=Geometry
    )
    assert (Original.brep is not None) is Geometry
    assert Original.metadata["solidworks_source_bytes"] == Payload
    assert Original.source.sha256 == CalcSha(Payload).hexdigest()
    assert all(Driver.value.unit == "mm" for Driver in Original.parameters)
    return Original
