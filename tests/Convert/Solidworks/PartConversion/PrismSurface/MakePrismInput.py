from hashlib import sha256 as CalcSha
from io import BytesIO
from json import loads as LoadJson

from convert import open_document as OpenDocument
from convert.adapters.base.WriteOptions import WriteOptions
from convert.adapters.solidworks.Core.Preparation.PrepareNative import PrepareNative
from convert.adapters.solidworks.Core.Writing.Measured.PartMeasureOpt import (
    KPartMeasureOpt,
)
from convert.adapters.solidworks.Core.Writing.Measured.ReadMeasInput import (
    ReadMeasInput,
)
from convert.adapters.solidworks.Core.Writing.Measured.ReadMeasRows import ReadMeasRows
from tests.Convert.Solidworks.PlainWriting.ColdQuick.ColdQuickCase import ColdQuickCase
from tests.Convert.Solidworks.PlainWriting.MakeEditSource import KEditRoot
from tests.Convert.Solidworks.PlainWriting.MakePlainDoc import MakePlainDoc
from tests.Convert.Solidworks.PlainWriting.MeasurePlainDoc import (
    KMeasuredCases,
    KMeasureRoot,
)


# the selected compressor must reproduce the exact measured archive independently of the host runtime
def MakePrismInput(
    RoleName: str, Quick: bool
) -> tuple[bytes, WriteOptions, dict[str, object]]:
    if RoleName in KMeasuredCases and Quick:
        Authored, Values, _ = ColdQuickCase(RoleName)
    elif RoleName in KMeasuredCases:
        Authored = MakePlainDoc(*KMeasuredCases[RoleName])
        Report = (
            KMeasureRoot / "re/solidworks/measurements/2026/SdkDefaultPartNative01.json"
        )
        Values = {
            "final_destination": rf"C:\KitSdkCandidates\{Authored.metadata['name']}.SLDPRT",
            "solidworks_classic_deflate": True,
            KPartMeasureOpt: {
                "written_at": 1794973072,
                "receipt": LoadJson(Report.read_bytes()),
            },
        }
    else:
        assert Quick
        Request = RoleName + ".json"
        Authored = OpenDocument(KEditRoot / "Requests" / Request)
        Values = {
            "final_destination": rf"C:\KitEncoderRoundTrip\{Authored.metadata['name']}.SLDPRT",
            "solidworks_quick_deflate": True,
            KPartMeasureOpt: LoadJson((KEditRoot / Request).read_bytes()),
        }
    Options = WriteOptions(values=Values)
    Epoch, Receipt = ReadMeasInput(Options)
    Payload = PrepareNative(Authored, BytesIO(), Epoch, Options).BytesValue
    assert [CalcSha(Payload).hexdigest()] == [
        Entry["candidate_sha256"]
        for Entry in ReadMeasRows(Receipt["builds"])
        if Entry["role"] == RoleName
    ]
    (Generated,) = (
        Phase
        for Phase in ReadMeasRows(Receipt["phases"])
        if Phase["role"] == RoleName + "Generated"
    )
    (Initial,) = (
        State
        for State in ReadMeasRows(Generated["states"])
        if State["role"] == "Initial"
    )
    return Payload, Options, Initial
