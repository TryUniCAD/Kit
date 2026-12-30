from json import dumps as DumpJson, loads as LoadJson
from pathlib import Path as FilePath
from typing import cast as CastValue

from convert.adapters.base.AdapterProtocols import CadReaderAdapter, CadWriterAdapter
from convert.adapters.json.Adapter import JsonAdapter
from convert.adapters.solidworks.Core.Adapter import SldprtAdapter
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
    HasReceipt: bool,
) -> CadDocument:
    Payload = (
        Source.expanduser().read_bytes()
        if type(Reader) is JsonAdapter and type(Writer) is SldprtWriter
        else None
    )
    Document = OpenDocument(
        Payload if Payload is not None else Source,
        SourceFormat=Reader.info.FormatId,
        Configuration=Configuration,
        StrictMode=True,
        IncludeBrep=not (
            HasReceipt
            and type(CastValue(object, Reader)) is SldprtAdapter
            and type(Writer) is JsonAdapter
        ),
    )
    if Payload is not None and KPartLocator in Document.metadata:
        Original = LoadJson(Payload, object_pairs_hook=ReadPartFields)
        Canonical = DumpJson(
            Original, sort_keys=True, ensure_ascii=False, allow_nan=False
        )
        if Canonical != ToJson(Document, IndentSize=None):
            raise ValueError("Measured part JSON lost or changed fields during import")
    return Document
