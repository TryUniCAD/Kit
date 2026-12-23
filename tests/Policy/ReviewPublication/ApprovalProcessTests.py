import json as JsonTools
import os as OsTools
import subprocess as ProcessTools
import sys as SysTools
import tempfile as TempTools
from pathlib import Path
from typing import cast

import pytest as Pytest

from tests.Policy.ReviewPublication.MakeApproval import MakeApproval


# the real publisher must separate ci from code approval while retaining every live approval boundary
@Pytest.mark.parametrize(
    "CaseName",
    (
        "pending",
        "failed",
        "draft",
        "conflict",
        "unknown",
        "stale",
        "late",
        "partial",
        "scope",
        "unsupported",
        "withdrawal",
        "scoped-five",
        "scoped-failed",
        "scoped-four",
        "scoped-blocking",
        "scoped-incomplete",
    ),
)
def CheckApproval(CaseName: str) -> None:
    RootPath = Path(__file__).resolve().parents[3]
    Config, Context, Report, Fixture = MakeApproval(RootPath, CaseName)
    with TempTools.TemporaryDirectory() as TempName:
        TempPath = Path(TempName)
        for FileName, Value in (
            ("Fixture.json", Fixture),
            ("ReviewInput/Context.json", Context),
            ("ReviewOutput/Report.json", Report),
            (".agents/skills/standard-pr-practice/ReviewBot.json", Config),
        ):
            FilePath = TempPath / FileName
            FilePath.parent.mkdir(parents=True, exist_ok=True)
            Written = FilePath.write_text(JsonTools.dumps(Value))
            assert Written > 0
        ShimPath = TempPath / ("gh.cmd" if OsTools.name == "nt" else "gh")
        FixturePath = RootPath / "tests/Policy/ReviewPublication/ApiFixture.py"
        Written = ShimPath.write_text(
            f'@"{SysTools.executable}" "{FixturePath}" %*\n'
            if OsTools.name == "nt"
            else f'#!/bin/sh\nexec "{SysTools.executable}" "{FixturePath}" "$@"\n'
        )
        assert Written > 0
        ShimPath.chmod(0o700)
        Result = ProcessTools.run(
            [SysTools.executable, str(RootPath / ".github/scripts/Review/Publish.py")],
            cwd=TempPath,
            env={
                **OsTools.environ,
                "PATH": str(TempPath)
                + OsTools.pathsep
                + OsTools.environ.get("PATH", ""),
                "PYTHONPATH": str(RootPath / ".github/scripts/Review"),
                "GITHUB_REPOSITORY": "example/repository",
                "REVIEW_APP_ID": str(
                    cast(dict[str, object], Fixture["reviewer"])["AppId"]
                ),
            },
            capture_output=True,
            text=True,
            timeout=30,
            check=False,
        )
        Requests = [
            JsonTools.loads(JsonLine)
            for JsonLine in (TempPath / "Requests.jsonl").read_text().splitlines()
        ]
    Reviews = [
        Entry["payload"]
        for Entry in Requests
        if Entry["route"].endswith("/reviews") and Entry["payload"] is not None
    ]
    if CaseName == "stale":
        assert Result.returncode != 0
        assert not Reviews
        return
    assert Result.returncode == 0, Result.stderr
    assert len(Reviews) == 1
    assert Reviews[0]["event"] == (
        "REQUEST_CHANGES"
        if CaseName in ("scoped-blocking", "withdrawal")
        else (
            "APPROVE"
            if CaseName in ("pending", "failed", "late", "scoped-five")
            else "COMMENT"
        )
    )
    Checks = [
        Entry["payload"]
        for Entry in Requests
        if Entry["route"].endswith("/check-runs") and Entry["payload"] is not None
    ]
    assert len(Checks) == 1
    assert Checks[0]["conclusion"] == (
        "failure"
        if CaseName in ("scoped-blocking", "withdrawal")
        else (
            "success"
            if CaseName in ("pending", "failed", "late", "scoped-five")
            else "neutral"
        )
    )
    Message = Reviews[0]["body"]
    assert Checks[0]["output"]["summary"] == Message
    assert Checks[0]["output"]["title"] in Message
    assert Message.endswith(
        "\n\nMention comment: 123\n\nReview snapshot: review:process-fixture"
    )
    assert "budget" not in Message.lower()
    Reason = {
        "draft": "The PR is a draft",
        "conflict": "has merge conflicts",
        "unknown": "has not confirmed mergeability",
        "withdrawal": "could not confirm withdrawal",
        "partial": "did not finish assessing",
        "scope": "do not match the stated scope",
        "scoped-four": "lacked the full required change to Evidence.md",
        "scoped-blocking": "P2 — Introduced error",
        "scoped-incomplete": "did not finish assessing",
        "scoped-failed": "failed before returning an assessment",
        "unsupported": "below the 4/5 approval threshold",
    }.get(CaseName, "The reviewed changes have no blocking findings")
    assert Reason in Message.partition("<details>")[0]
    if CaseName in ("scoped-failed", "unsupported"):
        assert Checks[0]["output"]["title"] == "Unscored"
        assert "3/5" not in Message and "No findings reported" not in Message
    if CaseName == "scoped-failed":
        assert "Selected 16 of 1832 changed files" in Message
        assert "not assessed" in Message
