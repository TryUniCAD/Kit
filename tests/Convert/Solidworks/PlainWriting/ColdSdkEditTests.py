from dataclasses import replace as ReplaceValue
from hashlib import sha256 as CalcSha
from io import BytesIO
from json import loads as LoadJson
from sys import platform as PlatformName
from zlib import ZLIB_RUNTIME_VERSION as DeflateRuntime

from pytest import mark as MarkTests, raises as ExpectError

from convert import convert as ConvertFile
from convert.api.ApiOpen import OpenDocument
from convert.adapters.base.WriteOptions import WriteOptions
from convert.adapters.solidworks.Core.Preparation.PrepareNative import PrepareNative
from convert.adapters.solidworks.Core.Writing.Measured.PartMeasureOpt import (
    KPartMeasureOpt,
)
from interchange.Features.FeatureExtrude import ExtrudeFeature
from tests.Convert.Solidworks.PlainWriting.MakeEditSource import KEditRoot


# two independently measured depths distinguish a real public edit from a compression refusal
@MarkTests.parametrize("Profile", ("Baseline", "HeldOut"))
def TestSdkEdit(Profile: str) -> None:
    Initial = Profile + "Reconstruction.json"
    Requests = KEditRoot / "Requests"
    Document = OpenDocument(Requests / Initial)
    Envelope = LoadJson((KEditRoot / Initial).read_bytes())
    Locator = rf"C:\KitEncoderRoundTrip\{Document.metadata['name']}.SLDPRT"
    Payload = PrepareNative(
        Document,
        BytesIO(),
        Envelope["written_at"],
        WriteOptions(values={"final_destination": Locator}),
    ).BytesValue
    OriginalDigest = Envelope["receipt"]["builds"][0]["candidate_sha256"]
    if CalcSha(Payload).hexdigest() != OriginalDigest:
        assert PlatformName != "win32" or "zlib-ng" not in DeflateRuntime
        Refused = BytesIO()
        with ExpectError(ValueError, match="no unique exact native measurement"):
            _ = ConvertFile(
                Payload,
                Refused,
                source_format="solidworks.sldprt",
                destination_format="interchange.json",
                write_values={KPartMeasureOpt: Envelope},
            )
        assert not Refused.getvalue()
        print(Profile, DeflateRuntime, "sdk_source_refused")
        return
    Digests: list[str] = []
    for NextFile in (Profile + "Edited.json", Initial):
        Portable = BytesIO()
        Export = ConvertFile(
            Payload,
            Portable,
            source_format="solidworks.sldprt",
            destination_format="interchange.json",
            write_values={KPartMeasureOpt: Envelope},
        )
        assert not Export.dropped
        Model = OpenDocument(Portable.getvalue(), SourceFormat="interchange.json")
        Desired = OpenDocument(Requests / NextFile)
        Length = Desired.parameters[0].value
        (Driver,) = Model.parameters
        (Feature,) = Model.feature_timeline
        assert type(Feature.definition) is ExtrudeFeature and Driver.value != Length
        Edited = ReplaceValue(
            Model,
            parameters=(ReplaceValue(Driver, value=Length),),
            feature_timeline=(
                ReplaceValue(
                    Feature, definition=ReplaceValue(Feature.definition, length=Length)
                ),
            ),
        )
        Envelope = LoadJson((KEditRoot / NextFile).read_bytes())
        Locator = rf"C:\KitEncoderRoundTrip\{Desired.metadata['name']}.SLDPRT"
        Output = BytesIO()
        Result = ConvertFile(
            Edited.to_json().encode("utf-8"),
            Output,
            source_format="interchange.json",
            destination_format="solidworks.sldprt",
            write_values={KPartMeasureOpt: Envelope, "final_destination": Locator},
        )
        assert (
            Result.application_usable and Result.vendor_loadable and not Result.dropped
        )
        Payload = Output.getvalue()
        Digest = CalcSha(Payload).hexdigest()
        assert Digest == Envelope["receipt"]["builds"][0]["candidate_sha256"]
        assert (
            OpenDocument(Payload, SourceFormat="solidworks.sldprt").parameters[0].value
            == Length
        )
        Digests.append(Digest)
    assert Digests[0] != Digests[1] == OriginalDigest
    print(Profile, DeflateRuntime, "sdk_restored", *Digests)
