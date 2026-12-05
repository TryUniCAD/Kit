import json as JsonTools
import os as OsTools
import subprocess as ProcessTools
import sys as SysTools
from pathlib import Path
from typing import cast

import pytest as Pytest

from tests.Policy.ReviewRuntime.MakeSourceCase import MakeSourceCase


# real transport entry must reject arbitrary destinations before touching any existing report or outside file
@Pytest.mark.skipif(
    OsTools.name == "nt", reason="process transport uses a posix executable"
)
@Pytest.mark.parametrize(
    "CaseName", ("traversal", "absolute", "wrongfirst", "wrongresume", "optimized")
)
def CheckPaths(TmpPath: Path, CaseName: str) -> None:
    RootPath = Path(__file__).resolve().parents[3]
    Context = MakeSourceCase(TmpPath, "success")
    Environment = {
        **OsTools.environ,
        "PATH": str(TmpPath) + OsTools.pathsep + OsTools.environ["PATH"],
        "PYTHONPATH": str(RootPath / ".github/scripts/Review")
        + OsTools.pathsep
        + str(RootPath),
        "GITHUB_RUN_ID": "1",
        "GITHUB_RUN_ATTEMPT": "1",
        "KIT_SCOPED_CASE": "malformed",
    }
    if CaseName == "optimized":
        Environment["PYTHONOPTIMIZE"] = "1"
    Result = ProcessTools.run(
        [
            SysTools.executable,
            "-P",
            "-c",
            "import json,sys;from Runtime.ModelArguments import ModelArguments;print(json.dumps(ModelArguments(json.loads(sys.argv[1]))))",
            JsonTools.dumps(
                {
                    **Context["review_runtime"],
                    "bundle_sha256": Context["bundle"]["sha256"],
                }
            ),
        ],
        cwd=TmpPath,
        env=Environment,
        capture_output=True,
        text=True,
        check=True,
        timeout=30,
    )
    Arguments = cast(list[str], JsonTools.loads(Result.stdout))
    Destination = {
        "traversal": "../../Outside.json",
        "optimized": "../../Outside.json",
        "absolute": str(TmpPath / "Outside.json"),
        "wrongfirst": "/output/Report-1.json",
        "wrongresume": "/output/Report-0.json",
    }[CaseName]
    Arguments[Arguments.index("--output-last-message") + 1] = Destination
    if CaseName == "wrongresume":
        Arguments[-1:] = ["resume", "11111111-1111-1111-1111-111111111111", "-"]
    for FileName in (
        "Outside.json",
        "ReviewOutput/Report-0.json",
        "ReviewOutput/Report-1.json",
        "ReviewOutput/Report.json",
    ):
        _ = (TmpPath / FileName).write_text("preserved fixture data")
    assert Arguments[0] == "docker"
    Rejected = ProcessTools.run(
        [SysTools.executable, str(TmpPath / "docker"), *Arguments[1:]],
        input="fixture",
        cwd=TmpPath,
        env=Environment,
        capture_output=True,
        text=True,
        timeout=30,
    )
    assert Rejected.returncode != 0
    assert not (TmpPath / "TransportCalls.jsonl").exists()
    for FileName in (
        "Outside.json",
        "ReviewOutput/Report-0.json",
        "ReviewOutput/Report-1.json",
        "ReviewOutput/Report.json",
    ):
        assert (TmpPath / FileName).read_text() == "preserved fixture data"
