from hashlib import sha256 as CalcSha
from io import BytesIO
from json import loads as LoadJson

from convert import convert as ConvertFile, open_document as OpenDocument
from convert.adapters.base.WriteOptions import WriteOptions
from convert.adapters.solidworks.Core.Preparation.PrepareNative import PrepareNative
from convert.adapters.solidworks.Core.Writing.Measured.PartMeasureOpt import (
    KPartMeasureOpt,
)
from convert.Commands.Qualified.ProjectPartJson import ProjectPartJson
from interchange.document.Models.DocumentModel import CadDocument
from tests.Convert.Solidworks.EdgeChamfers.MakeChmfDoc import (
    ChmfCase,
    KMeasuredChmfs,
    MakeChmfDoc,
)
from tests.Convert.Solidworks.PlainWriting.MeasurePlainDoc import KMeasureRoot


# only the disclosed pair can pass measured export while independent edge cases exercise offline readback
def MakeBevelCase(Request: ChmfCase) -> tuple[CadDocument, dict[str, object]]:
    Folder = KMeasureRoot / "re/solidworks/measurements/2026"
    Receipt = LoadJson(
        (Folder / "ChamferDistancePairDisclosedNative01.json").read_bytes()
    )
    Locator = rf"{Request.FolderValue}\{Request.NameValue}.SLDPRT"
    Values: dict[str, object] = {
        "final_destination": Locator,
        "solidworks_classic_deflate": True,
        KPartMeasureOpt: {"written_at": Request.WrittenAt, "receipt": Receipt},
    }
    Payload = PrepareNative(
        MakeChmfDoc(Request), BytesIO(), Request.WrittenAt, WriteOptions(values=Values)
    ).BytesValue
    Digest = CalcSha(Payload).hexdigest()
    if Request not in KMeasuredChmfs:
        Requests = LoadJson((Folder / "PartWriterRequests.json").read_bytes())
        assert [Digest] == [
            Entry["sha256"]
            for Packet in Requests["generated_files"]
            if Packet.get("part") == Request.NameValue
            for Entry in Packet["files"]
            if Entry["compressor"] == "1.3.1"
        ]
        Native = OpenDocument(
            Payload, source_format="solidworks.sldprt", include_brep=False
        )
        return ProjectPartJson(Native, Locator, Request.WrittenAt), Values
    SlotValue = KMeasuredChmfs.index(Request)
    assert Digest == Receipt["candidates"][SlotValue]["candidate_sha256"]
    Target = BytesIO()
    Result = ConvertFile(
        Payload,
        Target,
        source_format="solidworks.sldprt",
        destination_format="interchange.json",
        allow_carrier=False,
        write_values=Values,
    )
    assert not Result.dropped and Result.document.source.sha256 == Digest
    TextValue = Target.getvalue()
    assert b"solidworks_source_bytes" not in TextValue and b"$bytes" not in TextValue
    return OpenDocument(TextValue, source_format="interchange.json"), Values
