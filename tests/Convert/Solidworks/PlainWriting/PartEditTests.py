from dataclasses import replace as ReplaceValue
from hashlib import sha256 as CalcSha
from io import BytesIO
from json import loads as LoadJson
from pathlib import Path as FilePath
from sys import platform as PlatformName
from zlib import ZLIB_RUNTIME_VERSION as DeflateRuntime

from pytest import mark as MarkTests

from convert.api.ApiOpen import OpenDocument
from convert.api.ApiWrite import WriteDocument
from convert.adapters.base.WriteOptions import WriteOptions
from convert.adapters.solidworks.Container.Format import KPartFormatId
from convert.adapters.solidworks.Core.Preparation.PrepareNative import PrepareNative
from convert.adapters.solidworks.Core.Writing.Measured.PartMeasureOpt import (
    KPartMeasureOpt,
)
from convert.Commands.Qualified.RestorePart import RestorePart
from interchange.Features.FeatureExtrude import ExtrudeFeature
from tests.Convert.Commands.CliProcess import CliProcess

# the edited profiles have independent native controls for both the baseline shape and the held out ring
KEditRoot = (
    FilePath(__file__).resolve().parents[4]
    / "re/solidworks/measurements/2026/EncoderRoundTrip"
)


# only the compression runtime reproducing the measured source may continue to the separately measured depth edit
@MarkTests.parametrize("Profile", ("Baseline", "HeldOut"))
def TestEditedJson(TmpPath: FilePath, Profile: str) -> None:
    Initial = Profile + "Reconstruction.json"
    Changed = Profile + "Edited.json"
    Requests = KEditRoot / "Requests"
    Document = OpenDocument(Requests / Initial)
    Receipt = KEditRoot / Initial
    Envelope = LoadJson(Receipt.read_bytes())
    Locator = rf"C:\KitEncoderRoundTrip\{Document.metadata['name']}.SLDPRT"
    Payload = PrepareNative(
        Document,
        BytesIO(),
        Envelope["written_at"],
        WriteOptions(values={"final_destination": Locator}),
    ).BytesValue
    Source = TmpPath / "Input.SLDPRT"
    Target = TmpPath / "Editable.json"
    _ = Source.write_bytes(Payload)
    Outcome = CliProcess(
        TmpPath,
        "convert",
        str(Source),
        str(Target),
        "--native-measurement",
        str(Receipt),
        "--json",
    )
    if (
        CalcSha(Payload).hexdigest()
        != Envelope["receipt"]["builds"][0]["candidate_sha256"]
    ):
        assert PlatformName != "win32" or "zlib-ng" not in DeflateRuntime
        assert (
            Outcome.returncode == 1
            and "no unique exact native measurement" in Outcome.stderr
        )
        assert not Target.exists()
        return
    assert Outcome.returncode == 0, Outcome.stdout + Outcome.stderr
    Source.unlink()
    Model = OpenDocument(Target)
    Desired = OpenDocument(Requests / Changed)
    Length = Desired.parameters[0].value
    (Driver,) = Model.parameters
    (Feature,) = Model.feature_timeline
    assert type(Feature.definition) is ExtrudeFeature
    assert Driver.value != Length
    Edited = ReplaceValue(
        Model,
        parameters=(ReplaceValue(Driver, value=Length),),
        feature_timeline=(
            ReplaceValue(
                Feature, definition=ReplaceValue(Feature.definition, length=Length)
            ),
        ),
    )
    _ = Target.write_text(Edited.to_json(), encoding="utf-8")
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
        == Length
    )
