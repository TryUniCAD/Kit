from io import BytesIO
from json import dumps as DumpJson, loads as LoadJson
from pathlib import Path as FilePath

from convert.adapters.base.WriteOptions import WriteOptions
from convert.adapters.solidworks.Core.Preparation.PrepareNative import PrepareNative
from convert.api.ApiOpen import OpenDocument
from convert.Commands.Qualified.ReadPartSizes import ReadPartSizes
from convert.Commands.Qualified.SetPartSizes import SetPartSizes
from tests.Convert.Commands.CliProcess import CliProcess
from tests.Convert.Solidworks.PlainWriting.LeaseMeasPath import LeaseMeasPath
from tests.Convert.Solidworks.PlainWriting.MeasurePlainDoc import KMeasureRoot
from tests.Convert.Solidworks.WidthDepth.MakeEqDoc import KSizedCases, MakeEqDoc


# deleting the native source proves that equation and sizes travel only through the edited json
def TestSizedCli(TmpPath: FilePath) -> None:
    CaseValue = KSizedCases[0]
    FileName = CaseValue[0] + ".SLDPRT"
    Receipt = TmpPath / "Measurement.json"
    Evidence = (
        KMeasureRoot
        / "re/solidworks/measurements/2026/SdkWidthDepthPreparationNative01.json"
    )
    _ = Receipt.write_text(
        DumpJson(
            {
                "written_at": 1795164000,
                "receipt": LoadJson(Evidence.read_bytes()),
                "solidworks_classic_deflate": True,
            }
        ),
        encoding="utf-8",
    )
    Payload = PrepareNative(
        MakeEqDoc(*CaseValue),
        BytesIO(),
        1795164000,
        WriteOptions(
            values={
                "final_destination": rf"C:\KitSdkCandidates\{FileName}",
                "solidworks_classic_deflate": True,
            }
        ),
    ).BytesValue
    Source, Model = TmpPath / "Source.SLDPRT", TmpPath / "Model.json"
    _ = Source.write_bytes(Payload)
    Options = ("--native-measurement", str(Receipt), "--json")
    Outcome = CliProcess(TmpPath, "convert", str(Source), str(Model), *Options)
    assert Outcome.returncode == 0, Outcome.stdout + Outcome.stderr
    Source.unlink()
    with LeaseMeasPath(TmpPath, FileName) as Target:
        Outcome = CliProcess(TmpPath, "convert", str(Model), str(Target), *Options)
        assert Outcome.returncode == 0, Outcome.stdout + Outcome.stderr
        assert Target.read_bytes() == Payload
        Document = OpenDocument(Model)
        Sizes = ReadPartSizes(Document)
        WidthId = Document.sketches[0].parameter_ids[0]
        Edited = SetPartSizes(Document, {**Sizes, WidthId: 41.5})
        _ = Model.write_text(Edited.to_json(), encoding="utf-8")
        Outcome = CliProcess(
            TmpPath, "convert", str(Model), str(Target), "--overwrite", *Options
        )
        assert Outcome.returncode == 1
        assert "no unique exact native measurement" in Outcome.stderr
        assert Target.read_bytes() == Payload
