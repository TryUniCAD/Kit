from json import dumps as DumpJson, loads as LoadJson
from pathlib import Path as FilePath

from convert.adapters.base.AdapterProtocols import CadReaderAdapter, CadWriterAdapter
from convert.adapters.json.Adapter import JsonAdapter
from convert.adapters.solidworks.Core.Writing.SldprtWriter import SldprtWriter
from convert.api.ApiOpen import OpenDocument
from convert.Commands.Qualified.ProjectPartJson import KPartLocator
from convert.Commands.Qualified.ReadPartFields import ReadPartFields
from interchange.document.Behavior.DocumentIo import ToJson
from interchange.document.Models.DocumentModel import CadDocument


# proof must cover the same input bytes before aliases or reader filters can hide unrepresented state
def ReadConversion(
    Source: FilePath,
    Reader: CadReaderAdapter,
    Writer: CadWriterAdapter,
    Configuration: str | None,
) -> CadDocument:
    Payload = (
        Source.expanduser().read_bytes()
        if type(Reader) is JsonAdapter and type(Writer) is SldprtWriter
        else None
    )
    try:
        Document = OpenDocument(
            Payload if Payload is not None else Source,
            SourceFormat=Reader.info.FormatId,
            Configuration=Configuration,
            StrictMode=True,
        )
    except TypeError as Error:
        if type(Reader) is not JsonAdapter:
            raise
        raise TypeError(
            f"{Error}. If you supplied a kit decode report, retry with the original "
            + "source or the Kit JSON model saved by kit convert."
        ) from Error
    if Payload is not None and KPartLocator in Document.metadata:
        Original = LoadJson(Payload, object_pairs_hook=ReadPartFields)
        Canonical = DumpJson(
            Original, sort_keys=True, ensure_ascii=False, allow_nan=False
        )
        if Canonical != ToJson(Document, IndentSize=None):
            raise ValueError("Measured part JSON lost or changed fields during import")
    return Document
