from json import loads as LoadJson
from typing import cast as CastValue

from convert.adapters.solidworks.Core.Writing.Measured.PartMeasureOpt import (
    KPartMeasureOpt,
)
from interchange.document.Models.DocumentModel import CadDocument
from tests.Convert.Solidworks.PlainWriting.MakePlainDoc import MakePlainDoc
from tests.Convert.Solidworks.PlainWriting.MeasurePlainDoc import (
    KMeasuredCases,
    KMeasureRoot,
)


# the quick archive must match the independent native measurement regardless of the host compressor
def ColdQuickCase(RoleName: str) -> tuple[CadDocument, dict[str, object], str]:
    NameValue, Corners, DepthValue = KMeasuredCases[RoleName]
    Report = (
        KMeasureRoot
        / "re/solidworks/measurements/2026/SdkDefaultPartZlibNgNative01.json"
    )
    Receipt = CastValue(dict[str, object], LoadJson(Report.read_bytes()))
    Cases = CastValue(list[dict[str, object]], Receipt["cases"])
    (Digest,) = (
        Entry["generated_sha256"] for Entry in Cases if Entry["role"] == RoleName
    )
    assert isinstance(Digest, str)
    Values: dict[str, object] = {
        KPartMeasureOpt: {"written_at": 1794973072, "receipt": Receipt},
        "solidworks_quick_deflate": True,
        "final_destination": rf"C:\KitSdkCandidates\{NameValue}.SLDPRT",
    }
    return MakePlainDoc(NameValue, Corners, DepthValue), Values, Digest
