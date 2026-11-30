import json as JsonTools
import os as OsTools
import subprocess as ProcessTools
import sys as SysTools
import tempfile as TempTools
from pathlib import Path

import pytest as Pytest

# the real review scripts resolve their trusted roots from this checkout
KRootPath = Path(__file__).resolve().parents[3]

# a recording gh program captures each invocation so route checks are observed at the real process boundary
KStubText = """import json, os, sys
with open(os.environ["GH_STUB_LOG"], "a") as LogFile:
    LogFile.write(json.dumps(sys.argv[1:]) + "\\n")
print(json.dumps({"body": "unrelated", "created_at": "t", "updated_at": "t", "user": {"type": "User"}}))
"""


# runner output locations must stay inside the checkout or trusted runner temporary root even through links or hostile roots
@Pytest.mark.parametrize(
    "CaseName", ("inside", "outside", "traversal", "symlink", "hostile")
)
def CheckPaths(CaseName: str) -> None:
    with (
        TempTools.TemporaryDirectory(dir=KRootPath) as InsideName,
        TempTools.TemporaryDirectory() as OutsideName,
    ):
        InsidePath = Path(InsideName)
        EventPath = InsidePath / "Event.json"
        _ = EventPath.write_text("{}")
        OutputPath = InsidePath / "Output.txt"
        Extra: dict[str, str] = {}
        if CaseName in ("outside", "hostile"):
            OutputPath = Path(OutsideName) / "Output.txt"
        if CaseName == "hostile":
            Extra["RUNNER_TEMP"] = "/"
        if CaseName == "traversal":
            OutputPath = InsidePath / ".." / ".." / ".." / "Output.txt"
        if CaseName == "symlink":
            LinkPath = InsidePath / "Linked"
            LinkPath.symlink_to(OutsideName, target_is_directory=True)
            OutputPath = LinkPath / "Output.txt"
        Environment = {
            EnvName: EnvValue
            for EnvName, EnvValue in OsTools.environ.items()
            if EnvName != "RUNNER_TEMP" or CaseName != "hostile"
        }
        Result = ProcessTools.run(
            [SysTools.executable, str(KRootPath / ".github/scripts/Review/Admit.py")],
            cwd=KRootPath,
            env={
                **Environment,
                **Extra,
                "GITHUB_EVENT_NAME": "schedule",
                "GITHUB_EVENT_PATH": str(EventPath),
                "GITHUB_OUTPUT": str(OutputPath),
            },
            capture_output=True,
            text=True,
            check=False,
            timeout=20,
        )
        Written = list(Path(OutsideName).rglob("Output.txt"))
    if CaseName == "inside":
        assert Result.returncode == 0, Result.stderr
        return
    assert Result.returncode != 0
    assert (
        "escapes its fixed workspace roots" in Result.stderr
        or "disagrees with the checkout layout" in Result.stderr
    ), Result.stderr
    assert not Written
    assert not (KRootPath.parent.parent / "Output.txt").exists()


# api routes from runner values must reach gh only when they match the strict route grammar
@Pytest.mark.parametrize(
    "RepoName",
    (
        "TryUniCAD/Kit",
        "TryUniCAD/Kit --method=DELETE",
        "TryUniCAD/../Kit",
        "TryUniCAD/%2e%2e",
        "TryUniCAD%2fKit/x",
    ),
)
def CheckRoutes(RepoName: str) -> None:
    with TempTools.TemporaryDirectory(dir=KRootPath) as TempName:
        TempPath = Path(TempName)
        StubPath = TempPath / "gh"
        _ = StubPath.write_text(f"#!{SysTools.executable}\n{KStubText}")
        StubPath.chmod(0o755)
        LogPath = TempPath / "Calls.jsonl"
        EventPath = TempPath / "Event.json"
        _ = EventPath.write_text(JsonTools.dumps({"inputs": {"comment": "5"}}))
        Result = ProcessTools.run(
            [
                SysTools.executable,
                str(KRootPath / ".github/scripts/Review/PollMentions.py"),
            ],
            cwd=KRootPath,
            env={
                **OsTools.environ,
                "PATH": f"{TempPath}{OsTools.pathsep}{OsTools.environ['PATH']}",
                "GH_STUB_LOG": str(LogPath),
                "GITHUB_REPOSITORY": RepoName,
                "GITHUB_EVENT_NAME": "workflow_dispatch",
                "GITHUB_EVENT_PATH": str(EventPath),
                "GITHUB_OUTPUT": str(TempPath / "Output.txt"),
            },
            capture_output=True,
            text=True,
            check=False,
            timeout=20,
        )
        Calls = (
            [JsonTools.loads(LogLine) for LogLine in LogPath.read_text().splitlines()]
            if LogPath.exists()
            else []
        )
    assert Result.returncode != 0
    if RepoName == "TryUniCAD/Kit":
        assert Calls == [
            [
                "api",
                "repos/TryUniCAD/Kit/issues/comments/5",
                "--hostname",
                "github.com",
            ]
        ]
        assert "Requested comment is unauthorized" in Result.stderr, Result.stderr
        return
    assert not Calls
    assert (
        "Unexpected API traversal" in Result.stderr
        if RepoName in ("TryUniCAD/../Kit", "TryUniCAD/%2e%2e", "TryUniCAD%2fKit/x")
        else "Unexpected API route" in Result.stderr
    ), Result.stderr
