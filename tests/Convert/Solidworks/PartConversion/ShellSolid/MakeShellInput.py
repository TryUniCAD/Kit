from hashlib import sha256 as CalcSha
from io import BytesIO
from json import loads as LoadJson

from convert.adapters.base.WriteOptions import WriteOptions
from convert.adapters.solidworks.Core.Preparation.PrepareNative import PrepareNative
from tests.Convert.Solidworks.OpenShells.MakeShellDoc import MakeShellDoc, ShellCase
from tests.Convert.Solidworks.PlainWriting.MeasurePlainDoc import KMeasureRoot


# the pending requests pin both compressors without granting permission to publish either archive
def MakeShellInput(
    Request: ShellCase, Quick: bool = False
) -> tuple[bytes, WriteOptions]:
    Options = WriteOptions(
        values={
            "final_destination": rf"{Request.FolderValue}\{Request.NameValue}.SLDPRT",
            "solidworks_classic_deflate": not Quick,
            "solidworks_quick_deflate": Quick,
        }
    )
    Payload = PrepareNative(
        MakeShellDoc(Request), BytesIO(), Request.WrittenAt, Options
    ).BytesValue
    Report = KMeasureRoot / "re/solidworks/measurements/2026/PartWriterRequests.json"
    Requests = LoadJson(Report.read_bytes())
    Compressor = "1.3.1.zlib-ng" if Quick else "1.3.1"
    assert [(len(Payload), CalcSha(Payload).hexdigest())] == [
        (Entry["bytes"], Entry["sha256"])
        for Packet in Requests["generated_files"]
        if Packet["family"] == "shell" and Packet["part"] == Request.NameValue
        for Entry in Packet["files"]
        if Entry["compressor"] == Compressor
    ]
    return Payload, Options
