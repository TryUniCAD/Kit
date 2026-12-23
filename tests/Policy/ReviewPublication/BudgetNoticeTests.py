import json as JsonTools
import os as OsTools
import subprocess as ProcessTools
import sys as SysTools
from pathlib import Path

import pytest as Pytest

from tests.Policy.ReviewPublication.NoticeFixture import NoticeFixture


# requested budget stops must publish one verified bot comment and no code approval across process retries
@Pytest.mark.parametrize("CaseName", ("daily", "review", "runtime", "missing"))
def CheckBudgetNote(TmpPath: Path, CaseName: str) -> None:
    RootPath = Path(__file__).resolve().parents[3]
    ConfigPath = TmpPath / ".agents/skills/standard-pr-practice"
    ConfigPath.mkdir(parents=True)
    _ = (ConfigPath / "ReviewBot.json").write_bytes(
        (RootPath / ".agents/skills/standard-pr-practice/ReviewBot.json").read_bytes()
    )
    for Folder in ("ReviewRequest", "ReviewInput", "ReviewUsage"):
        (TmpPath / Folder).mkdir()
    _ = (TmpPath / "ReviewRequest/Event.json").write_text(
        JsonTools.dumps({"issue": {"number": 7}})
    )
    _ = (TmpPath / "ReviewInput/Context.json").write_text(
        JsonTools.dumps(
            {
                "evidence": {
                    "pull_number": 7,
                    "head_sha": "1" * 40,
                    "review_id": "review:fixture",
                },
                "mention_comment": 11,
            }
        )
    )
    _ = (TmpPath / "ReviewUsage/Usage.json").write_text(
        JsonTools.dumps(
            {"status": "timeout" if CaseName == "runtime" else "budget_exhausted"}
        )
    )
    NoticeFixture(TmpPath)
    if CaseName == "missing":
        (TmpPath / "ReviewInput/Context.json").unlink()
    _ = (TmpPath / "Event.json").write_text(
        JsonTools.dumps({"inputs": {"comment": "11"}})
    )
    for _ in range(2):
        Result = ProcessTools.run(
            [
                SysTools.executable,
                "-m",
                "Usage.ReportBudget" if CaseName == "daily" else "FailReview",
            ],
            cwd=TmpPath,
            env={
                **OsTools.environ,
                "PATH": str(TmpPath) + OsTools.pathsep + OsTools.environ["PATH"],
                "PYTHONPATH": str(RootPath / ".github/scripts/Review"),
                "GITHUB_REPOSITORY": "TryUniCAD/Kit",
                "GITHUB_RUN_ID": "9999",
                "GITHUB_RUN_ATTEMPT": "1",
                "GITHUB_EVENT_NAME": "workflow_dispatch",
                "GITHUB_EVENT_PATH": str(TmpPath / "Event.json"),
            },
            capture_output=True,
            text=True,
            check=False,
            timeout=30,
        )
        assert Result.returncode == 0, Result.stderr
    State = JsonTools.loads((TmpPath / "Forge.json").read_text())
    assert len(State["comments"]) == 1
    Message = State["comments"][0]["body"]
    assert Message.startswith("## Not approved\n\n**Unscored**")
    assert "**Why approval was withheld**" in Message
    assert {
        "missing": "could not recover the requested revision",
        "runtime": "timed out",
        "daily": "No review capacity was available",
        "review": "stopped before the assessment was ready",
    }[CaseName] in Message
    assert "[Workflow log]" in Message
    assert not any(
        Word in Message.lower() for Word in ("budget", "spending", "$", "/5")
    )
    if CaseName != "missing":
        assert len(State["checks"]) == 2
        for Check in State["checks"]:
            assert Check["conclusion"] == (
                "failure" if CaseName == "runtime" else "neutral"
            )
            assert Message.startswith(Check["output"]["summary"])
            assert "budget" not in Check["output"]["title"].lower()
    assert not any(Route.endswith("/reviews") for Route in State["routes"])
