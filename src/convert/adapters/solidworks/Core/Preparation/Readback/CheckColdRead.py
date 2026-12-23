from convert.adapters.base.ReadOptions import ReadOptions
from convert.adapters.solidworks.Container.Container import SldprtArchive
from convert.adapters.solidworks.Core.Reading.ReadAdapter import (
    ReadNativePart,
    SldprtReader,
)
from interchange.document.Behavior.DocumentIo import ToJson
from interchange.document.Models.DocumentModel import CadDocument


# matching the source projection prevents omitted geometry from hiding changes to retained state
def CheckColdRead(
    Document: CadDocument, Payload: bytes, *, IncludeBrep: bool | None = None
) -> None:
    BrepMode = Document.brep is not None if IncludeBrep is None else IncludeBrep
    SourceName = Document.source.path
    Archive = SldprtArchive.from_bytes(Payload, SourceName)
    Expected = ReadNativePart(
        SldprtReader(),
        Archive,
        Payload,
        SourceName,
        ReadOptions(include_brep=BrepMode),
    )
    if (Expected.brep is not None) != BrepMode or ToJson(
        Document, IndentSize=None
    ) != ToJson(Expected, IndentSize=None):
        raise ValueError("SOLIDWORKS cold readback differs from its regenerated part")
