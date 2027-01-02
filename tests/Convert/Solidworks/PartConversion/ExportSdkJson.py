from io import BytesIO, StringIO
from pathlib import Path as FilePath

from convert import convert as ConvertFile, write_document as WriteDocument
from convert.adapters.solidworks.Core.Writing.Measured.PartMeasureOpt import (
    KPartMeasureOpt,
)
from interchange.document.Models.DocumentModel import CadDocument


# caller streams need identical protection for file conversion and typed publication
def ExportSdkJson(
    Source: FilePath | CadDocument,
    Output: BytesIO | StringIO,
    Envelope: dict[str, object],
) -> None:
    Values = {KPartMeasureOpt: Envelope}
    if isinstance(Source, FilePath):
        Result = ConvertFile(
            Source,
            Output,
            destination_format="interchange.json",
            write_values=Values,
        ).output
    else:
        Result = WriteDocument(
            Source, Output, destination_format="interchange.json", values=Values
        )
    assert Result.application_usable and Result.vendor_loadable and not Result.dropped
