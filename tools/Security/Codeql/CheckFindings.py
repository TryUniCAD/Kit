from typing import Any

import json as JsonTools
import os as OsTools
from pathlib import Path

from tools.Security.Codeql.Classify import Classify
from tools.Security.Codeql.ReadOwnership import ReadOwnership


# native sarif remains untouched while a separate receipt records every blocking and advisory result
def MainRun() -> int:
    RootPath = Path.cwd()
    Owners = ReadOwnership(RootPath)
    Paths = sorted((RootPath / "CodeqlResults").rglob("*.sarif"))
    if not Paths:
        raise ValueError("CodeQL produced no SARIF output")
    Records: list[dict[str, Any]] = []
    for FilePath in Paths:
        for RunInfo in JsonTools.loads(FilePath.read_text()).get("runs", []):
            Rules = {
                RuleInfo["id"]: RuleInfo
                for RuleInfo in RunInfo.get("tool", {})
                .get("driver", {})
                .get("rules", [])
            }
            for Result in RunInfo.get("results", []):
                if any(
                    EntryInfo.get("kind") == "inSource"
                    for EntryInfo in Result.get("suppressions", [])
                ):
                    continue
                Package = Classify(Result, Rules.get(Result.get("ruleId"), {}), Owners)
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
        for FileName in ("blocking", "advisory")
    }
    print(JsonTools.dumps(Counts))
    if OsTools.environ.get("GITHUB_STEP_SUMMARY"):
        with Path(OsTools.environ["GITHUB_STEP_SUMMARY"]).open("a") as Stream:
            _ = Stream.write(
                "CodeQL classification: "
                + JsonTools.dumps(Counts)
                + ". Full locations, messages and dependency identities are retained in CodeqlClassification.json and original SARIF artifacts.\n"
            )
    return 1 if Counts["blocking"] else 0


if __name__ == "__main__":
    raise SystemExit(MainRun())
