from hashlib import sha256 as HashBytes

from convert import open_document as OpenDocument
from convert.adapters.solidworks.Container.Format import KPartFormatId
from interchange.document.Models.DocumentModel import CadDocument
from tests.Convert.Solidworks.JoinedAxis.HingeWireTests import HingeBytes
from tests.Convert.Solidworks.JoinedAxis.MakeAxisDoc import KAxisSeed, MakeAxisDoc
from tests.Convert.Solidworks.JoinedBoss.MakeJoinedDoc import KStockBounds


# a plane query must bind to actual recovered identities after the document has crossed the neutral wire format
def OpenHinge(Height: float, IncludeBrep: bool) -> CadDocument:
    Raised: KStockBounds = (*KAxisSeed[:4], Height)
    Payload = HingeBytes(MakeAxisDoc("HingePlane", Raised=Raised))
    Document = OpenDocument(
        Payload, source_format=KPartFormatId, include_brep=IncludeBrep
    )
    Restored = CadDocument.from_json(Document.to_json())
    assert Restored == Document and Restored.validate() == ()
    assert Restored.source.sha256 == HashBytes(Payload).hexdigest()
    assert Restored.metadata["solidworks_source_bytes"] == Payload
    assert (Restored.brep is not None) == IncludeBrep
    return Restored
