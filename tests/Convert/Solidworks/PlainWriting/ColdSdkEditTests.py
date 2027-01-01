from hashlib import sha256 as CalcSha
from io import BytesIO
from json import loads as LoadJson
from sys import platform as PlatformName
from zlib import ZLIB_RUNTIME_VERSION as DeflateRuntime

from pytest import mark as MarkTests, raises as ExpectError

from convert.api.ApiOpen import OpenDocument
from convert.adapters.base.WriteOptions import WriteOptions
from convert.adapters.solidworks.Core.Preparation.PrepareNative import PrepareNative
from tests.Convert.Solidworks.PlainWriting.ColdDocuments.ExportDepthMut import (
    ExportDepthMut,
)
from tests.Convert.Solidworks.PlainWriting.EditSdkDepth import EditSdkDepth
from tests.Convert.Solidworks.PlainWriting.MakeEditSource import KEditRoot


# two independently measured depths distinguish a real public edit from a compression refusal
@MarkTests.parametrize("Profile", ("Baseline", "HeldOut"))
@MarkTests.parametrize("UseDocument", (False, True), ids=("convert", "write_document"))
def TestSdkEdit(Profile: str, UseDocument: bool) -> None:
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
            ExportDepthMut(Payload, Envelope, Refused, UseDocument)
        assert not Refused.getvalue()
        print(
            Profile,
            DeflateRuntime,
            "document_source_refused" if UseDocument else "sdk_source_refused",
        )
        return
    Digests: list[str] = []
    for NextFile in (Profile + "Edited.json", Initial):
        Payload = EditSdkDepth(Payload, Envelope, NextFile, UseDocument)
        Envelope = LoadJson((KEditRoot / NextFile).read_bytes())
        Digests.append(CalcSha(Payload).hexdigest())
    assert Digests[0] != Digests[1] == OriginalDigest
    print(
        Profile,
        DeflateRuntime,
        "document_restored" if UseDocument else "sdk_restored",
        *Digests,
    )
