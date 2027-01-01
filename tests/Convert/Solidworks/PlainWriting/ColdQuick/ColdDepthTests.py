from hashlib import sha256 as CalcSha
from io import BytesIO
from json import dumps as DumpJson, loads as LoadJson
from pathlib import Path as FilePath
from sys import platform as PlatformName

from pytest import mark as MarkTests

from convert import convert as ConvertFile, open_document as OpenDocument
from tests.Convert.Solidworks.PlainWriting.ColdQuick.QuickExport import QuickExport
from convert.adapters.solidworks.Core.Writing.Measured.PartMeasureOpt import (
    KPartMeasureOpt,
)
from convert.api.EditPartSizes import EditPartSizes
from tests.Convert.Commands.CliProcess import CliProcess
from tests.Convert.Solidworks.PlainWriting.MakeEditSource import KEditRoot
from tests.Convert.Solidworks.PlainWriting.VerifyEditCli import VerifyEditCli


# an independent depth measurement must match after the original archive has been deleted on every compression runtime
@MarkTests.parametrize("Profile", ("Baseline", "HeldOut"))
def TestQuickDepth(TmpPath: FilePath, Profile: str) -> None:
    Target = QuickExport(TmpPath, Profile)
    Model = OpenDocument(Target)
    Changed = Profile + "Edited.json"
    Requests = KEditRoot / "Requests"
    Packing = {"solidworks_quick_deflate": True}
    Receipt = TmpPath / "Measurement.json"
    Options = ("--native-measurement", str(Receipt), "--json")
    Desired = OpenDocument(Requests / Changed)
    Length = Desired.parameters[0].value
    (Driver,) = Model.parameters
    assert Driver.value != Length and type(Length.value) is float
    Edited = EditPartSizes(Model, {Driver.id: Length.value})
    _ = Target.write_text(Edited.to_json(), encoding="utf-8")
    Evidence = LoadJson((KEditRoot / Changed).read_bytes())
    Destination = rf"C:\KitEncoderRoundTrip\{Desired.metadata['name']}.SLDPRT"
    Stream = BytesIO()
    Result = ConvertFile(
        Target,
        Stream,
        destination_format="solidworks.sldprt",
        allow_carrier=False,
        write_values={
            **Packing,
            KPartMeasureOpt: Evidence,
            "final_destination": Destination,
        },
    )
    assert Result.vendor_loadable and Result.application_usable and not Result.dropped
    Restored = Stream.getvalue()
    Expected = Evidence["receipt"]["builds"][0]["candidate_sha256"]
    assert CalcSha(Restored).hexdigest() == Expected != Model.source.sha256
    _ = Receipt.write_text(DumpJson({**Evidence, **Packing}), encoding="utf-8")
    if PlatformName == "win32":
        VerifyEditCli(Target, Receipt, Destination, Restored)
    Output = TmpPath / "Edited.SLDPRT"
    _ = Output.write_bytes(Restored)
    Reopened = TmpPath / "Reopened.json"
    Outcome = CliProcess(TmpPath, "convert", str(Output), str(Reopened), *Options)
    assert Outcome.returncode == 0, Outcome.stdout + Outcome.stderr
    Fresh = OpenDocument(Reopened)
    assert Fresh.source.sha256 == Expected and Fresh.parameters[0].value == Length
