import json as JsonTools
import os as OsTools
import subprocess as ProcessTools
import sys as SysTools
import tempfile as TempTools
from pathlib import Path
from typing import cast

from tests.Policy.ReviewPublication.MakeApproval import MakeApproval


# publication needs a real command and captured requests to exercise live revision checks and identity verification
def RunApproval(
    CaseName: str,
) -> tuple[ProcessTools.CompletedProcess[str], list[dict[str, object]]]:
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
        Requests: list[dict[str, object]] = [
            JsonTools.loads(JsonLine)
            for JsonLine in (TempPath / "Requests.jsonl").read_text().splitlines()
        ]
    return Result, Requests
