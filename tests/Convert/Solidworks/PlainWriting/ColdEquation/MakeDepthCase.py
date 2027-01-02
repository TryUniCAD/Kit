from hashlib import sha256 as CalcSha
from io import BytesIO
from json import loads as LoadJson
from pathlib import Path as FilePath

from convert import convert as ConvertFile
from convert import open_document as OpenDocument, write_document as WriteDocument
from convert.adapters.solidworks.Core.Writing.Measured.PartMeasureOpt import (
    KPartMeasureOpt,
)
from interchange.document.Models.DocumentModel import CadDocument
from tests.Convert.Solidworks.PlainWriting.MeasurePlainDoc import KMeasureRoot
from tests.Convert.Solidworks.WidthDepth.MakeEqDoc import KSizedCases, MakeEqDoc


# the two measured rectangle archives share every length and locator so their digests isolate the depth relationship
def MakeDepthCase(
    Folder: FilePath, Linked: bool
) -> tuple[CadDocument, dict[str, object], str, str]:
    Request = KSizedCases[0] if Linked else KSizedCases[1]
    Report = (
        KMeasureRoot
        / "re/solidworks/measurements/2026/SdkWidthDepthPreparationNative01.json"
    )
    Receipt = LoadJson(Report.read_bytes())
    Cases = Receipt["cases"]
    Derived = Cases["Reference"]["generated_sha256"]
    Driving = Cases["Plain"]["generated_sha256"]
    Before, After = (Derived, Driving) if Linked else (Driving, Derived)
    assert Before != After
    Values: dict[str, object] = {
        KPartMeasureOpt: {"written_at": 1795164000, "receipt": Receipt},
        "solidworks_classic_deflate": True,
        "final_destination": rf"C:\KitSdkCandidates\{Request[0]}.SLDPRT",
    }
    Source = Folder / "Original.SLDPRT"
    Output = BytesIO()
    Result = WriteDocument(
        MakeEqDoc(*Request),
        Output,
        destination_format="solidworks.sldprt",
        allow_carrier=False,
        values=Values,
    )
    assert Result.vendor_loadable and Result.application_usable and not Result.dropped
    _ = Source.write_bytes(Output.getvalue())
    assert CalcSha(Source.read_bytes()).hexdigest() == Before
    Target = Folder / "Original.json"
    Export = ConvertFile(Source, Target, allow_carrier=False, write_values=Values)
    assert not Export.dropped
    Source.unlink()
    Payload = Target.read_bytes()
    assert b"solidworks_source_bytes" not in Payload and b"$bytes" not in Payload
    Model = OpenDocument(Target)
    Target.unlink()
    assert Model.source.sha256 == Before
    return Model, Values, Before, After
