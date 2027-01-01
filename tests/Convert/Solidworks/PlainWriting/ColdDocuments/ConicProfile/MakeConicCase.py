from hashlib import sha256 as CalcSha
from io import BytesIO
from json import loads as LoadJson
from typing import cast as CastValue

from convert import convert as ConvertFile
from convert import open_document as OpenDocument, write_document as WriteDocument
from convert.adapters.solidworks.Core.Writing.Measured.PartMeasureOpt import (
    KPartMeasureOpt,
)
from interchange.document.Models.DocumentModel import CadDocument
from tests.Convert.Solidworks.CircleWriting.MakeCircleDoc import MakeCircleDoc
from tests.Convert.Solidworks.EllipseWriting.MakeEllipseDoc import (
    KEvidenceRoot,
    MakeEllipseDoc,
    ReadEllipseCase,
)

# the two disclosed circle profiles exercise distinct driving conventions on the same support
KCircleInputs = (
    ("SDK circle radius alpha", (-4.275, 6.825), 8.725, 12.475, False),
    ("SDK circle diameter beta", (7.125, -5.675), 22.95, 17.825, True),
)


# each independently authored source must match its measured archive before an edit can rely on its projection
def MakeConicCase(Ellipse: bool, Second: bool) -> tuple[CadDocument, dict[str, object]]:
    Index = int(Second)
    if Ellipse:
        Neutral = MakeEllipseDoc(Index)
        Receipt, Entry, _ = ReadEllipseCase(Index)
        WrittenAt, Locator = Entry["written_at"], Entry["locator"]
        Digest = Entry["archive_sha256"]
    else:
        Inputs = KCircleInputs[Index]
        Neutral = MakeCircleDoc(*Inputs)
        Receipt = LoadJson((KEvidenceRoot / "SdkCircleNative01.json").read_bytes())
        WrittenAt, Locator = 1794974400, rf"C:\KitSdkCandidates\{Inputs[0]}.SLDPRT"
        Cases = CastValue(list[dict[str, object]], Receipt["cases"])
        Digest = Cases[Index]["candidate_sha256"]
    Values: dict[str, object] = {
        "final_destination": Locator,
        "solidworks_classic_deflate": True,
        KPartMeasureOpt: {"written_at": WrittenAt, "receipt": Receipt},
    }
    Output = BytesIO()
    Written = WriteDocument(
        Neutral,
        Output,
        destination_format="solidworks.sldprt",
        allow_carrier=False,
        values=Values,
    )
    assert (
        Written.vendor_loadable and Written.application_usable and not Written.dropped
    )
    assert CalcSha(Output.getvalue()).hexdigest() == Digest
    Target = BytesIO()
    Export = ConvertFile(
        Output.getvalue(),
        Target,
        source_format="solidworks.sldprt",
        destination_format="interchange.json",
        allow_carrier=False,
        write_values=Values,
    )
    Payload = Target.getvalue()
    assert not Export.dropped and Export.document.source.sha256 == Digest
    assert b"solidworks_source_bytes" not in Payload and b"$bytes" not in Payload
    return OpenDocument(Payload, source_format="interchange.json"), Values
