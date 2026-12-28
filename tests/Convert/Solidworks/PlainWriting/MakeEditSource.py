from hashlib import sha256 as CalcSha
from io import BytesIO
from json import loads as LoadJson
from pathlib import Path as FilePath
from sys import platform as PlatformName
from zlib import ZLIB_RUNTIME_VERSION as DeflateRuntime

from convert.api.ApiOpen import OpenDocument
from convert.adapters.base.WriteOptions import WriteOptions
from convert.adapters.solidworks.Core.Preparation.PrepareNative import PrepareNative
from tests.Convert.Commands.CliProcess import CliProcess

# the edited profiles have independent native controls for both the baseline shape and the held out ring
KEditRoot = (
    FilePath(__file__).resolve().parents[4]
    / "re/solidworks/measurements/2026/EncoderRoundTrip"
)


# only the compression runtime reproducing the measured source may continue to the separately measured depth edit
def MakeEditSource(TmpPath: FilePath, Profile: str) -> tuple[FilePath, bytes] | None:
    Initial = Profile + "Reconstruction.json"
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
        return None
    assert Outcome.returncode == 0, Outcome.stdout + Outcome.stderr
    Source.unlink()
    return Target, Payload
