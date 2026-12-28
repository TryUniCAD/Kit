from hashlib import sha256 as CalcSha
from io import BytesIO
from json import loads as LoadJson
from pathlib import Path as FilePath
from sys import platform as PlatformName

from pytest import mark as MarkTests

from convert.api.ApiOpen import OpenDocument
from convert.api.ApiWrite import WriteDocument
from convert.adapters.solidworks.Container.Format import KPartFormatId
from convert.adapters.solidworks.Core.Writing.Measured.PartMeasureOpt import (
    KPartMeasureOpt,
)
from convert.Commands.Qualified.RestorePart import RestorePart
from tests.Convert.Solidworks.PlainWriting.EditBossDepth import EditBossDepth
from tests.Convert.Solidworks.PlainWriting.ReportEdit import ReportEdit
from tests.Convert.Solidworks.PlainWriting.VerifyEditCli import VerifyEditCli
from tests.Convert.Solidworks.PlainWriting.MakeEditSource import (
    KEditRoot,
    MakeEditSource,
)


# changing both length owners must reproduce the independently measured native edit without source access
@MarkTests.parametrize("Profile", ("Baseline", "HeldOut"))
def TestEditedJson(TmpPath: FilePath, Profile: str) -> None:
    Prepared = MakeEditSource(TmpPath, Profile)
    if Prepared is None:
        ReportEdit(Profile, "refused")
        return
    Target, Original = Prepared
    Changed = Profile + "Edited.json"
    Requests = KEditRoot / "Requests"
    Before = OpenDocument(Requests / (Profile + "Reconstruction.json"))
    Desired = OpenDocument(Requests / Changed)
    EditBossDepth(Target, Before, Desired)
    Evidence = LoadJson((KEditRoot / Changed).read_bytes())
    Destination = rf"C:\KitEncoderRoundTrip\{Desired.metadata['name']}.SLDPRT"
    Values: dict[str, object] = {
        KPartMeasureOpt: Evidence,
        "final_destination": Destination,
    }
    Restored = RestorePart(OpenDocument(Target), Destination, Values)
    Stream = BytesIO()
    Result = WriteDocument(
        Restored,
        Stream,
        DestFormat=KPartFormatId,
        InputValues=Values,
        AllowCarrier=False,
    )
    assert Result.vendor_loadable and Result.application_usable and not Result.dropped
    assert (
        CalcSha(Stream.getvalue()).hexdigest()
        == Evidence["receipt"]["builds"][0]["candidate_sha256"]
    )
    assert (
        OpenDocument(Stream.getvalue(), SourceFormat=KPartFormatId).parameters[0].value
        == Desired.parameters[0].value
    )
    if PlatformName == "win32":
        VerifyEditCli(Target, Profile, Original, Stream.getvalue())
        ReportEdit(Profile, "cli_restored", Original, Stream.getvalue())
    else:
        ReportEdit(Profile, "stream_edited", Original, Stream.getvalue())
