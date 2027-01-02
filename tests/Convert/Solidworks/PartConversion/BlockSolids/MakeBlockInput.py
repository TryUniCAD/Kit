from hashlib import sha256 as CalcSha
from io import BytesIO
from json import loads as LoadJson

from convert.adapters.base.WriteOptions import WriteOptions
from convert.adapters.solidworks.Core.Preparation.PrepareNative import PrepareNative
from convert.adapters.solidworks.Core.Writing.Measured.PartMeasureOpt import (
    KPartMeasureOpt,
)
from tests.Convert.Solidworks.EdgeChamfers.MakeChmfDoc import KChmfCases, MakeChmfDoc
from tests.Convert.Solidworks.PlainWriting.MeasurePlainDoc import KMeasureRoot
from tests.Convert.Solidworks.WidthDepth.MakeEqDoc import KSizedCases, MakeEqDoc


# only the first two archives of each family have native measurements while the others have pending requests
def MakeBlockInput(Bevel: bool, Index: int) -> tuple[bytes, int, WriteOptions]:
    Folder = KMeasureRoot / "re/solidworks/measurements/2026"
    if Bevel:
        Request = KChmfCases[Index]
        Neutral = MakeChmfDoc(Request)
        WrittenAt, NameValue = Request.WrittenAt, Request.NameValue
        Locator = rf"{Request.FolderValue}\{NameValue}.SLDPRT"
        Receipt = LoadJson(
            (Folder / "ChamferDistancePairDisclosedNative01.json").read_bytes()
        )
    else:
        Inputs = KSizedCases[Index]
        Neutral = MakeEqDoc(*Inputs)
        WrittenAt, NameValue = 1795164000, Inputs[0]
        Locator = rf"C:\KitSdkCandidates\{NameValue}.SLDPRT"
        Receipt = LoadJson(
            (Folder / "SdkWidthDepthPreparationNative01.json").read_bytes()
        )
    Options = WriteOptions(
        values={
            "final_destination": Locator,
            "solidworks_classic_deflate": True,
            KPartMeasureOpt: {"written_at": WrittenAt, "receipt": Receipt},
        }
    )
    Payload = PrepareNative(Neutral, BytesIO(), WrittenAt, Options).BytesValue
    Digest = CalcSha(Payload).hexdigest()
    if Index >= 2:
        Requests = LoadJson((Folder / "PartWriterRequests.json").read_bytes())
        assert [Digest] == [
            Entry["sha256"]
            for Packet in Requests["generated_files"]
            if Packet.get("part") == NameValue
            for Entry in Packet["files"]
            if Entry["compressor"] == "1.3.1"
        ]
    elif Bevel:
        assert Digest == Receipt["candidates"][Index]["candidate_sha256"]
    else:
        Label = ("Reference", "Plain")[Index]
        assert Digest == Receipt["cases"][Label]["generated_sha256"]
    return Payload, WrittenAt, Options
