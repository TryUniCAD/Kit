from json import dumps as EncodeJson
from pathlib import Path as FilePath
from subprocess import CompletedProcess

from tests.CliResearch.ResearchClient import ResearchCli


# comparison regressions must cross the installed cli and serialized evidence boundary
def CompareSolid(
    TmpPath: FilePath, DocumentPath: FilePath, Evidence: dict[str, object]
) -> CompletedProcess[str]:
    EvidencePath = TmpPath / "Observed.json"
    _ = EvidencePath.write_text(EncodeJson(Evidence), encoding="utf-8")
    return ResearchCli(
        TmpPath,
        "api",
        "compare",
        "solidworks",
        "--document",
        str(DocumentPath),
        "--measurement",
        str(EvidencePath),
        "--output",
        str(TmpPath / "Compared.json"),
    )
