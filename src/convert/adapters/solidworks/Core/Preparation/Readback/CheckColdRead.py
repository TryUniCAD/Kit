from convert.adapters.base.ReadOptions import ReadOptions
from convert.adapters.solidworks.Container.Container import SldprtArchive
from convert.adapters.solidworks.Core.Adapter import ReadNativePart, SldprtAdapter
from interchange.document.Behavior.DocumentIo import ToJson
from interchange.document.Models.DocumentModel import CadDocument


# matching the source projection prevents omitted geometry from hiding changes to retained state
def CheckColdRead(Document: CadDocument, Payload: bytes) -> None:
    SourceName = Document.source.path
    Expected = ReadNativePart(
        SldprtAdapter(),
        SldprtArchive.from_bytes(Payload, SourceName),
        Payload,
        SourceName,
        ReadOptions(include_brep=Document.brep is not None),
    )
    if ToJson(Document, IndentSize=None) != ToJson(Expected, IndentSize=None):
        raise ValueError("SOLIDWORKS cold readback differs from its regenerated part")
