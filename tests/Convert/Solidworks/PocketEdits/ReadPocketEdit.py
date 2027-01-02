from hashlib import sha256 as CalcSha

from convert import open_document as OpenDocument
from convert.adapters.solidworks.Core.Adapter import KSourceBytesKey
from interchange.document.Models.DocumentModel import CadDocument
from tests.Convert.Solidworks.PocketWriting.MakePocketDoc import MakePocketDoc
from tests.Convert.Solidworks.PocketWriting.PocketPrepTests import BuildPocket


# the same authenticated archive must support a depth edit with or without a materialized boundary
def ReadPocketEdit(
    Label: str, Quick: bool, Geometry: bool, Depth: float | None = None
) -> CadDocument:
    Payload, _ = BuildPocket(MakePocketDoc(Label, Depth), Quick)
    Original = OpenDocument(
        Payload, source_format="solidworks.sldprt", include_brep=Geometry
    )
    assert (Original.brep is not None) is Geometry
    assert Original.metadata[KSourceBytesKey] == Payload
    assert Original.source.sha256 == CalcSha(Payload).hexdigest()
    assert all(
        Driver.name == "D1" and Driver.value.unit == "mm"
        for Driver in Original.parameters
    )
    return Original
