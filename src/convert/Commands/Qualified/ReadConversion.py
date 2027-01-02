from json import loads as LoadJson
from typing import cast as CastValue

from convert.adapters.base.AdapterProtocols import CadReaderAdapter, CadWriterAdapter
from convert.adapters.base.ContractTypes import KSourceType
from convert.adapters.json.Adapter import JsonAdapter
from convert.adapters.json.StreamIo import ReadText
from convert.adapters.solidworks.Core.Adapter import SldprtAdapter
from convert.adapters.solidworks.Core.Writing.SldprtWriter import SldprtWriter
from convert.api.ApiOpen import OpenDocument
from convert.Commands.Qualified.ProjectPartJson import KPartLocator
from convert.Commands.Qualified.ReadModelFields import ReadModelFields
from interchange.document.Models.DocumentModel import CadDocument


# proof must cover the same input bytes before aliases or reader filters can hide unrepresented state
def ReadConversion(
    Source: KSourceType,
    Reader: CadReaderAdapter,
    Writer: CadWriterAdapter,
    Configuration: str | None,
    HasReceipt: bool,
    *,
    IncludeBrep: bool = True,
    IncludeTess: bool = True,
    StrictMode: bool = True,
) -> CadDocument:
    Payload = (
        ReadText(Source).encode("utf-8")
        if type(Reader) is JsonAdapter and type(Writer) is SldprtWriter
        else None
    )
    try:
        Document = OpenDocument(
            Payload if Payload is not None else Source,
            SourceFormat=Reader.info.FormatId,
            Configuration=Configuration,
            IncludeBrep=IncludeBrep
            and not (
                HasReceipt
                and type(CastValue(object, Reader)) is SldprtAdapter
                and type(Writer) is JsonAdapter
            ),
            IncludeTess=IncludeTess,
            StrictMode=StrictMode,
        )
    except TypeError as Error:
        if type(Reader) is not JsonAdapter:
            raise
        raise TypeError(
            f"{Error}. If you supplied a kit decode report, retry with the original "
            + "source or the Kit JSON model saved by kit convert."
        ) from Error
    if Payload is not None and KPartLocator not in Document.metadata:
        _ = LoadJson(Payload, object_pairs_hook=ReadModelFields)
    return Document
