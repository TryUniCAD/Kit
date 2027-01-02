from hashlib import sha256 as CalcSha
from io import BytesIO
from json import loads as LoadJson
from typing import cast as CastValue

from convert.adapters.base.WriteOptions import WriteOptions
from convert.adapters.solidworks.Core.Preparation.PrepareNative import PrepareNative
from convert.adapters.solidworks.Core.Writing.Measured.PartMeasureOpt import (
    KPartMeasureOpt,
)
from tests.Convert.Solidworks.CircleWriting.MakeCircleDoc import MakeCircleDoc
from tests.Convert.Solidworks.EllipseWriting.MakeEllipseDoc import (
    KEllipseCases,
    KEvidenceRoot,
    MakeEllipseDoc,
    ReadEllipseCase,
)

# signed centres and reversed top planes distinguish a spatial cylinder from a sketch extrusion along global height
KCircleCases = (
    ("SDK circle radius alpha", (-4.275, 6.825), 8.725, 12.475, False, False),
    ("SDK circle diameter beta", (7.125, -5.675), 22.95, 17.825, True, False),
    ("Kit circle offline gamma", (-31.4, 12.65), 14.3, 6.35, True, False),
    ("Kit circle reversed delta", (18.35, -9.4), 6.15, 21.7, False, True),
    ("Kit circle reversed epsilon", (-2.9, -13.75), 41.6, 4.45, True, True),
    ("Kit circle small offset", (2.0**-17, 6.825), 8.725, 12.475, False, False),
)


# stale geometry must be the only difference when the original archive is prepared again
def MakeSolidInput(Ellipse: bool, Index: int) -> tuple[bytes, int, WriteOptions]:
    if Ellipse:
        Neutral = MakeEllipseDoc(Index)
        Receipt, Entry, _ = ReadEllipseCase(min(Index, 1))
        WrittenAt = Entry["written_at"]
        assert type(WrittenAt) is int
        Locator = str(Entry["locator"]).replace(
            KEllipseCases[min(Index, 1)][0], KEllipseCases[Index][0]
        )
        Digest = Entry["archive_sha256"] if Index < 2 else None
    else:
        Inputs = KCircleCases[Index]
        Neutral = MakeCircleDoc(*Inputs)
        Receipt = LoadJson((KEvidenceRoot / "SdkCircleNative01.json").read_bytes())
        WrittenAt, Locator = 1794974400, rf"C:\KitSdkCandidates\{Inputs[0]}.SLDPRT"
        Cases = CastValue(list[dict[str, object]], Receipt["cases"])
        Digest = Cases[Index]["candidate_sha256"] if Index < 2 else None
    Options = WriteOptions(
        values={
            "final_destination": Locator,
            "solidworks_classic_deflate": True,
            KPartMeasureOpt: {"written_at": WrittenAt, "receipt": Receipt},
        }
    )
    Payload = PrepareNative(Neutral, BytesIO(), WrittenAt, Options).BytesValue
    if Index < 2:
        assert CalcSha(Payload).hexdigest() == Digest
    return Payload, WrittenAt, Options
