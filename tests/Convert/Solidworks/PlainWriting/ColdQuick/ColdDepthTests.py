from hashlib import sha256 as CalcSha
from io import BytesIO
from json import loads as LoadJson
from pathlib import Path as FilePath
from sys import platform as PlatformName

from pytest import mark as MarkTests, raises as ExpectError

from convert import convert as ConvertFile, open_document as OpenDocument
from tests.Convert.Solidworks.PlainWriting.ColdQuick.QuickExport import QuickExport
from convert.adapters.solidworks.Core.Writing.Measured.PartMeasureOpt import (
    KPartMeasureOpt,
)
from convert.api.EditPartSizes import EditPartSizes
from tests.Convert.Solidworks.PlainWriting.MakeEditSource import KEditRoot
from tests.Convert.Solidworks.PlainWriting.ColdQuick.QuickExport import QuickCli
from tests.Convert.Solidworks.PlainWriting.VerifyEditCli import VerifyEditCli
from interchange.document.Models.DocumentModel import CadDocument


# an unmeasured equivalent length must leave the same destination ready for a measured conversion
def DepthStream(Model: CadDocument, Values: dict[str, object]) -> BytesIO:
    (Driver,) = Model.parameters
    Stream = BytesIO()
    Nearby = EditPartSizes(Model, {Driver.id: 15.626000000000001})
    with ExpectError(ValueError, match="no unique exact native measurement"):
        _ = ConvertFile(
            BytesIO(Nearby.to_json().encode()),
            Stream,
            source_format="interchange.json",
            destination_format="solidworks.sldprt",
            allow_carrier=False,
            write_values=Values,
        )
    assert not Stream.getvalue() and Stream.tell() == 0
    return Stream


# an independent depth measurement must match after the original archive has been deleted on every compression runtime
@MarkTests.parametrize("Profile", ("Baseline", "HeldOut"))
def TestQuickDepth(TmpPath: FilePath, Profile: str) -> None:
    Target = QuickExport(TmpPath, Profile)
    Model = OpenDocument(Target)
    Changed = Profile + "Edited.json"
    Packing = {"solidworks_quick_deflate": True}
    Desired = OpenDocument(KEditRoot / "Requests" / Changed)
    Length = Desired.parameters[0].value
    (Driver,) = Model.parameters
    assert Driver.value != Length and type(Length.value) is float
    Edited = EditPartSizes(Model, {Driver.id: Length.value})
    _ = Target.write_text(Edited.to_json(), encoding="utf-8")
    Evidence = LoadJson((KEditRoot / Changed).read_bytes())
    Destination = rf"C:\KitEncoderRoundTrip\{Desired.metadata['name']}.SLDPRT"
    Values: dict[str, object] = {
        **Packing,
        KPartMeasureOpt: Evidence,
        "final_destination": Destination,
    }
    Stream = DepthStream(Model, Values)
    Result = ConvertFile(
        Target,
        Stream,
        destination_format="solidworks.sldprt",
        allow_carrier=False,
        write_values=Values,
    )
    assert Result.vendor_loadable and Result.application_usable and not Result.dropped
    Restored = Stream.getvalue()
    Expected = Evidence["receipt"]["builds"][0]["candidate_sha256"]
    assert CalcSha(Restored).hexdigest() == Expected != Model.source.sha256
    Output = TmpPath / "Edited.SLDPRT"
    _ = Output.write_bytes(Restored)
    Reopened = TmpPath / "Reopened.json"
    Receipt = QuickCli(Output, Reopened, {**Evidence, **Packing})
    if PlatformName == "win32":
        VerifyEditCli(Target, Receipt, Destination, Restored)
    Fresh = OpenDocument(Reopened)
    assert Fresh.source.sha256 == Expected and Fresh.parameters[0].value == Length
