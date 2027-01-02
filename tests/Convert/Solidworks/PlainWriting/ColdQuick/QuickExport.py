from hashlib import sha256 as CalcSha
from io import BytesIO
from json import dumps as DumpJson, loads as LoadJson
from pathlib import Path as FilePath

from convert import open_document as OpenDocument
from convert.adapters.base.WriteOptions import WriteOptions
from convert.adapters.solidworks.Core.Preparation.PrepareNative import PrepareNative
from tests.Convert.Commands.CliProcess import CliProcess
from tests.Convert.Solidworks.PlainWriting.MakeEditSource import KEditRoot


# each cli invocation must receive its own complete evidence envelope including the compressor switch
def QuickCli(
    Source: FilePath, Target: FilePath, Envelope: dict[str, object]
) -> FilePath:
    Receipt = Source.with_suffix(".json")
    _ = Receipt.write_text(DumpJson(Envelope), encoding="utf-8")
    Options = ("--native-measurement", str(Receipt), "--json")
    Outcome = CliProcess(Source.parent, "convert", str(Source), str(Target), *Options)
    assert Outcome.returncode == 0, Outcome.stdout + Outcome.stderr
    return Receipt


# an export must match the independent source digest before its archive can be removed
def QuickExport(TmpPath: FilePath, Profile: str) -> FilePath:
    Initial = Profile + "Reconstruction.json"
    Requests = KEditRoot / "Requests"
    Authored = OpenDocument(Requests / Initial)
    Original = LoadJson((KEditRoot / Initial).read_bytes())
    Locator = rf"C:\KitEncoderRoundTrip\{Authored.metadata['name']}.SLDPRT"
    Packing = {"solidworks_quick_deflate": True}
    Payload = PrepareNative(
        Authored,
        BytesIO(),
        Original["written_at"],
        WriteOptions(values={**Packing, "final_destination": Locator}),
    ).BytesValue
    Digest = Original["receipt"]["builds"][0]["candidate_sha256"]
    assert CalcSha(Payload).hexdigest() == Digest
    Source = TmpPath / "Input.SLDPRT"
    _ = Source.write_bytes(Payload)
    Target = TmpPath / "Editable.json"
    _ = QuickCli(Source, Target, {**Original, **Packing})
    Source.unlink()
    Model = OpenDocument(Target)
    assert Model.source.sha256 == Digest
    return Target
