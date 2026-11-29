import json as JsonTools
import os as OsTools
import subprocess as ProcessTools
import sys as SysTools
import tempfile as TempTools
from pathlib import Path
from time import time
from typing import cast

import pytest as Pytest

from tests.Policy.ReviewPublication.CreateInput import CreateInput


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
        "expired",
        "partial",
    ),
)
def CheckApproval(CaseName: str) -> None:
    RootPath = Path(__file__).resolve().parents[3]
    Context, Report = CreateInput(RootPath, "clean")
    Config = JsonTools.loads(
        (RootPath / ".agents/skills/standard-pr-practice/ReviewBot.json").read_text()
    )
    Context.update(
        {
            "title": "Recorded delivery",
            "body": "Recorded scope",
            "review_deadline": time() + 300,
        }
    )
    cast(dict[str, object], Context["evidence"]).update(
        {
            "pull_number": 123,
            "repository_id": 123,
            "base_ref": "main",
            "authorized_request": True,
        }
    )
    if CaseName == "expired":
        Context["review_deadline"] = 0
    if CaseName == "partial":
        Context["input_complete"] = False
        Report["complete"] = False
    RepoData = {"full_name": "example/repository", "id": 123}
    Fixture = {
        "ci": "failed" if CaseName == "failed" else "pending",
        "reviewer": Config["Reviewers"][0],
        "pull": {
            "state": "open",
            "head": {
                "sha": "c" * 40 if CaseName == "stale" else "a" * 40,
                "repo": RepoData,
            },
            "base": {"ref": "main", "repo": RepoData},
            "title": Context["title"],
            "body": Context["body"],
            "draft": CaseName == "draft",
            "mergeable": None if CaseName == "unknown" else CaseName != "conflict",
        },
    }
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
                "REVIEW_APP_ID": str(Config["Reviewers"][0]["AppId"]),
            },
            capture_output=True,
            text=True,
            timeout=30,
            check=False,
        )
        Requests = [
            JsonTools.loads(Line)
            for Line in (TempPath / "Requests.jsonl").read_text().splitlines()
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
        "APPROVE" if CaseName in ("pending", "failed") else "COMMENT"
    )
    Checks = [
        Entry["payload"]
        for Entry in Requests
        if Entry["route"].endswith("/check-runs") and Entry["payload"] is not None
    ]
    assert len(Checks) == 1
    assert Checks[0]["conclusion"] == (
        "success" if CaseName in ("pending", "failed") else "neutral"
    )
