from json import loads as DecodeJson
from pathlib import Path as FilePath
from subprocess import run as RunProcess
from sys import executable as KPythonPath, platform as KPlatform

from tests.CliResearch.ResearchRoot import ResearchRoot


# actual sdk intervals must overlap across independent processes while controller receipts and serial output remain valid
def CheckParallel(TmpPath: FilePath) -> None:
    RootPath = ResearchRoot()
    Launcher = FilePath(KPythonPath).with_name(
        "kit.exe" if KPlatform == "win32" else "kit"
    )
    Result = RunProcess(
        (
            KPythonPath,
            str(RootPath / "re/automation/CatalogueReader/ParallelAcceptance.py"),
            str(RootPath),
            str(TmpPath),
            str(Launcher),
        ),
        cwd=TmpPath,
        capture_output=True,
        text=True,
        check=False,
        timeout=660,
    )
    assert Result.returncode == 0, Result.stderr or Result.stdout
    Report = DecodeJson(Result.stdout)
    assert Report["mode"] == "worker_processes"
    assert Report["completed"] >= 2 and len(Report["reader_pids"]) >= 2
    assert Report["maximum_pair_overlap_ns"] > 0
