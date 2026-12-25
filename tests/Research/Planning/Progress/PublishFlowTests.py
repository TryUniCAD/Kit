from json import dumps as EncodeJson
from json import loads as DecodeJson
from pathlib import Path as FilePath
from subprocess import run as RunProcess
from sys import executable as PythonExec

from tests.Research.Planning.Progress.MakeSnapshot import MakeSnapshot
from tests.Research.Planning.Progress.RunProgress import RunProgress


# real git publication must isolate generated assets and refuse preview snapshots
def CheckPublish(TmpPath: FilePath) -> None:
    RootPath = FilePath(__file__).resolve().parents[4]
    Process = RunProgress(TmpPath, MakeSnapshot())
    assert Process.returncode == 0, Process.stderr
    RemotePath = TmpPath / "Remote.git"
    Process = RunProcess(
        ["git", "init", "--bare", str(RemotePath)],
        capture_output=True,
        text=True,
        check=False,
    )
    assert Process.returncode == 0
    Command = [
        PythonExec,
        str(RootPath / "re/automation/Planning/Progress/Publish.py"),
        "--input",
        str(TmpPath / "Output"),
        "--remote",
        str(RemotePath),
    ]
    Process = RunProcess(Command, capture_output=True, text=True, check=False)
    assert Process.returncode != 0 and "Preview snapshots" in Process.stderr
    ReportPath = TmpPath / "Output/Progress.json"
    ReportData = DecodeJson(ReportPath.read_text(encoding="utf-8"))
    ReportData["Preview"] = False
    _ = ReportPath.write_text(EncodeJson(ReportData), encoding="utf-8")
    Process = RunProcess(Command, capture_output=True, text=True, check=False)
    assert Process.returncode == 0, Process.stderr
    Process = RunProcess(
        [
            "git",
            "--git-dir",
            str(RemotePath),
            "ls-tree",
            "--name-only",
            "progress-live",
        ],
        capture_output=True,
        text=True,
        check=False,
    )
    assert Process.returncode == 0
    assert set(Process.stdout.splitlines()) == {
        "Solidworks.svg",
        "Fusion.svg",
        "Features.md",
        "Progress.json",
    }
    Process = RunProcess(Command, capture_output=True, text=True, check=False)
    assert Process.returncode == 0 and "unchanged" in Process.stdout
