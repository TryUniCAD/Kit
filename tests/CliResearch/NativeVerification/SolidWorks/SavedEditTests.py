from json import loads as DecodeJson
from pathlib import Path as FilePath

from pytest import mark as TestMark

from tests.CliResearch.NativeVerification.SolidWorks.CompareSolid import CompareSolid
from tests.CliResearch.NativeVerification.SolidWorks.SavedEditSource import (
    SavedEditSource,
)
from tests.CliResearch.ResearchRoot import ResearchRoot


# exact saved controls must retain complete semantics across public decoding and cli comparison
@TestMark.parametrize("CaseName", ("Run01", "Run10"))
def CheckSavedEdit(TmpPath: FilePath, CaseName: str) -> None:
    DocumentPath = SavedEditSource(TmpPath, CaseName)
    EvidencePath = (
        ResearchRoot()
        / "re/solidworks/measurements/2026/SavedEditRepair/Fixtures"
        / (CaseName + ".json")
    )
    Result = CompareSolid(TmpPath, DocumentPath, DecodeJson(EvidencePath.read_bytes()))
    assert Result.returncode == 0, Result.stderr or Result.stdout
    Report = DecodeJson((TmpPath / "Compared.json").read_bytes())
    assert Report["full_semantics_verified"] is True
    assert Report["semantic_gaps"] == []
    assert Report["native_acceptance"] is Report["live_batch_verified"] is False
