from hashlib import sha256 as CalcSha
from io import BytesIO
from json import loads as LoadJson

from convert.adapters.base.WriteOptions import WriteOptions
from convert.adapters.solidworks.Core.Preparation.PrepareNative import PrepareNative
from convert.adapters.solidworks.Core.Writing.Measured.PartMeasureOpt import (
    KPartMeasureOpt,
)
from tests.Convert.Solidworks.PlainWriting.MeasurePlainDoc import KMeasureRoot
from tests.Convert.Solidworks.SweepWriting.MakeSweepDoc import (
    KMeasuredSweeps,
    KSweepCases,
    MakeSweepDoc,
)

# the measured states and pending compressor variants have independent archive digests
KSweepReports = KMeasureRoot / "re/solidworks/measurements/2026"


# nested wire compression changes two stream contents so both encoders must reproduce complete pinned archives
def MakeSweepInput(Index: int, Quick: bool = False) -> tuple[bytes, WriteOptions]:
    Request = KSweepCases[Index]
    Receipt = LoadJson((KSweepReports / "SdkStandardSweepReceipt01.json").read_bytes())
    Locator = rf"{Request.FolderValue}\{Request.NameValue}.SLDPRT"
    Options = WriteOptions(
        values={
            "final_destination": Locator,
            "solidworks_quick_deflate": Quick,
            "solidworks_classic_deflate": not Quick,
            KPartMeasureOpt: {"written_at": Request.WrittenAt, "receipt": Receipt},
        }
    )
    Payload = PrepareNative(
        MakeSweepDoc(Request), BytesIO(), Request.WrittenAt, Options
    ).BytesValue
    Digest = CalcSha(Payload).hexdigest()
    if not Quick and Request in KMeasuredSweeps:
        assert Digest == Receipt["cases"][Index]["archive_sha256"]
    else:
        Requests = LoadJson((KSweepReports / "PartWriterRequests.json").read_bytes())
        Compressor = "1.3.1.zlib-ng" if Quick else "1.3.1"
        assert [Digest] == [
            Entry["sha256"]
            for Packet in Requests["generated_files"]
            if Packet.get("part") == Request.NameValue
            for Entry in Packet["files"]
            if Entry["compressor"] == Compressor
        ]
    return Payload, Options
