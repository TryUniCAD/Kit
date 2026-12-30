import json as JsonTools
import os as OsTools
import subprocess as ProcessTools
import sys as SysTools
from pathlib import Path

import pytest as Pytest

from tests.Policy.ReviewPublication.NoticeFixture import NoticeFixture


# interrupted requests must publish one verified explanation without a score or code approval
@Pytest.mark.parametrize(
    "CaseName", ("daily", "review", "runtime", "missing", "image", "skipped")
)
def CheckBudgetNote(TmpPath: Path, CaseName: str) -> None:
    RootPath = Path(__file__).resolve().parents[3]
    ConfigPath = ".agents/skills/standard-pr-practice/ReviewBot.json"
    for FileName, Payload in (
        (ConfigPath, JsonTools.loads((RootPath / ConfigPath).read_text())),
        ("ReviewRequest/Event.json", {"issue": {"number": 7}}),
        (
            "ReviewInput/Context.json",
            {
                "evidence": {
                    "pull_number": 7,
                    "head_sha": "1" * 40,
                    "review_id": "review:fixture",
                },
                **({} if CaseName == "image" else {"mention_comment": 11}),
            },
        ),
        (
            "ReviewUsage/Usage.json",
            {
                "status": {
                    "runtime": "timeout",
                    "image": "model_not_started",
                    "skipped": "model_not_started",
                }.get(CaseName, "budget_exhausted")
            },
        ),
        ("Event.json", {"inputs": {"comment": "11"}}),
    ):
        FilePath = TmpPath / FileName
        FilePath.parent.mkdir(parents=True, exist_ok=True)
        _ = FilePath.write_text(JsonTools.dumps(Payload))
    NoticeFixture(TmpPath)
    if CaseName == "missing":
        (TmpPath / "ReviewInput/Context.json").unlink()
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
                "REVIEW_IMAGE_STATUS": "failure" if CaseName == "image" else "skipped",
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
        "image": "could not prepare its runtime image. The assessment never started",
        "skipped": "stopped before the assessment started",
        "daily": "No review capacity was available",
        "review": "stopped before the assessment was ready",
    }[CaseName] in Message
    assert (
        CaseName not in ("image", "skipped") or "Coverage: **not assessed**" in Message
    )
    assert "[Workflow log]" in Message
    assert not any(
        Phrase in Message.lower() for Phrase in ("budget", "spending", "$", "/5")
    )
    if CaseName != "missing":
        assert len(State["checks"]) == 2
        for Check in State["checks"]:
            assert Check["conclusion"] == (
                "failure" if CaseName in ("runtime", "image", "skipped") else "neutral"
            )
            assert Message.startswith(Check["output"]["summary"])
            assert "budget" not in Check["output"]["title"].lower()
    assert not any(Route.endswith("/reviews") for Route in State["routes"])
