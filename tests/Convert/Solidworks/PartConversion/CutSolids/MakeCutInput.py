from hashlib import sha256 as CalcSha
from io import BytesIO
from json import loads as LoadJson

from convert.adapters.base.WriteOptions import WriteOptions
from convert.adapters.solidworks.Core.Preparation.PrepareNative import PrepareNative
from convert.adapters.solidworks.Core.Writing.Measured.PartMeasureOpt import (
    KPartMeasureOpt,
)
from tests.Convert.Solidworks.PlainWriting.MeasurePlainDoc import KMeasureRoot
from tests.Convert.Solidworks.StockCut.MakeCutDoc import (
    CutCase,
    KCutCases,
    KMeasuredCuts,
    KNotchCuts,
    MakeCutDoc,
)

# moving the cutter just inside the left edge exercises a notch larger than a semicircle
KMajorNotch = KNotchCuts[0]._replace(CircleValue=(4.0, 14.5, 5.625))

# the selected stock receipt binds both the archive and the observed individual solids
KCutReports = KMeasureRoot / "re/solidworks/measurements/2026"


# the same source locator and epoch must recreate each pinned archive without promoting an unmeasured shape
def MakeCutInput(Request: CutCase, Quick: bool = False) -> tuple[bytes, WriteOptions]:
    Receipt = LoadJson((KCutReports / "TwoStockColdNative01.json").read_bytes())
    Options = WriteOptions(
        values={
            "final_destination": rf"C:\KitSdkCandidates\{Request.NameValue}.SLDPRT",
            "solidworks_classic_deflate": not Quick,
            "solidworks_quick_deflate": Quick,
            KPartMeasureOpt: {"written_at": Request.WrittenAt, "receipt": Receipt},
        }
    )
    Payload = PrepareNative(
        MakeCutDoc(Request), BytesIO(), Request.WrittenAt, Options
    ).BytesValue
    Digest = CalcSha(Payload).hexdigest()
    if not Quick and Request in KMeasuredCuts:
        assert Digest == Receipt["plan"]["candidate_sha256"]
    elif Request in KCutCases:
        Requests = LoadJson((KCutReports / "PartWriterRequests.json").read_bytes())
        Compressor = "1.3.1.zlib-ng" if Quick else "1.3.1"
        assert [Digest] == [
            Entry["sha256"]
            for Packet in Requests["generated_files"]
            if Packet.get("part") == Request.NameValue
            for Entry in Packet["files"]
            if Entry["compressor"] == Compressor
        ]
    return Payload, Options
