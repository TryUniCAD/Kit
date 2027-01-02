from io import BytesIO

from convert import convert as ConvertFile
from convert import open_document as OpenDocument, write_document as WriteDocument
from convert.adapters.solidworks.Core.Writing.Measured.PartMeasureOpt import (
    KPartMeasureOpt,
)


# both public routes must reject an unmeasured source before its driving depth can be edited
def ExportDepthMut(
    Payload: bytes, Envelope: dict[str, object], Portable: BytesIO, UseDocument: bool
) -> None:
    Values = {KPartMeasureOpt: Envelope}
    if UseDocument:
        Native = OpenDocument(Payload, source_format="solidworks.sldprt")
        Result = WriteDocument(
            Native,
            Portable,
            destination_format="interchange.json",
            allow_carrier=False,
            values=Values,
        )
        assert not Result.dropped
    else:
        Export = ConvertFile(
            Payload,
            Portable,
            source_format="solidworks.sldprt",
            destination_format="interchange.json",
            write_values=Values,
        )
        assert not Export.dropped
