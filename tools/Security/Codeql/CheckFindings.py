import json as JsonTools
import os as OsTools
from pathlib import Path
from typing import cast

from tools.Security.Codeql.Classify import Classify
from tools.Security.Codeql.ReadOwnership import ReadOwnership
from tools.Security.Codeql.ReadRule import ReadRule

# the workflow writes the complete changed file list beside the sarif results it scopes
KChangedList = "CodeqlChangedFiles.bin"


# a requested changed file list must be readable and non empty so skipped diff analysis cannot widen or void the gate
def ReadChanged(RootPath: Path) -> set[str] | None:
    if OsTools.environ.get("CODEQL_CHANGED_SCOPE") != "1":
        return None
    Names = {
        Entry.removeprefix("./")
        for Entry in (RootPath / KChangedList).read_text().split("\0")
        if Entry
    }
    if not Names:
        raise ValueError("Changed file list is empty")
    return Names


# only a primary location outside every changed file is out of scope and unlocated results stay blocking
def IsOutOfScope(Result: dict[str, object], Changed: set[str] | None) -> bool:
    if Changed is None:
        return False
    for Location in cast(
        list[dict[str, dict[str, dict[str, object]]]], Result.get("locations", [])
    ):
        Address = (
            Location.get("physicalLocation", {}).get("artifactLocation", {}).get("uri")
        )
        if not isinstance(Address, str):
            return False
        return Address.removeprefix("file://").removeprefix("./") not in Changed
    return False


# native sarif remains untouched while a separate receipt records every blocking advisory and out of scope result
def MainRun() -> int:
    RootPath = Path.cwd()
    Owners = ReadOwnership(RootPath)
    Changed = ReadChanged(RootPath)
    Paths = sorted((RootPath / "CodeqlResults").rglob("*.sarif"))
    if not Paths:
        raise ValueError("CodeQL produced no SARIF output")
    Records: list[dict[str, object]] = []
    for FilePath in Paths:
        for RunInfo in JsonTools.loads(FilePath.read_text()).get("runs", []):
            for Result in RunInfo.get("results", []):
                if any(
                    EntryInfo.get("kind") == "inSource"
                    for EntryInfo in Result.get("suppressions", [])
                ):
                    continue
                if IsOutOfScope(Result, Changed):
                    Records.append(
                        {
                            "classification": "out_of_scope",
                            "dependency": None,
                            "result": Result,
                        }
                    )
                    continue
                Package = Classify(
                    Result, ReadRule(Result, RunInfo.get("tool", {})), Owners
                )
                Records.append(
                    {
                        "classification": "advisory" if Package else "blocking",
                        "dependency": Package,
                        "result": Result,
                    }
                )
    Output = RootPath / "CodeqlClassification.json"
    _ = Output.write_text(JsonTools.dumps(Records, indent=2) + "\n")
    Counts = {
        FileName: sum(EntryInfo["classification"] == FileName for EntryInfo in Records)
        for FileName in ("blocking", "advisory", "out_of_scope")
    }
    print(JsonTools.dumps(Counts))
    _ = (RootPath / "CodeqlSummary.md").write_text(
        "CodeQL classification: "
        + JsonTools.dumps(Counts)
        + ". Full findings and locked dependency identities are retained in CodeqlClassification.json and original SARIF artifacts.\n"
    )
    return 1 if Counts["blocking"] else 0


if __name__ == "__main__":
    raise SystemExit(MainRun())
