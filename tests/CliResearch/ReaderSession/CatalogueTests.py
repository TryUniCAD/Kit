from json import loads as DecodeJson
from pathlib import Path as FilePath
from subprocess import run as RunProcess
from sys import executable as KPythonPath, platform as KPlatform

from tests.CliResearch.ResearchRoot import ResearchRoot


# installed catalogue workers must retain controller receipts while sharing one real sdk reader
def CheckCatalogue(TmpPath: FilePath) -> None:
    RootPath = ResearchRoot()
    Launcher = FilePath(KPythonPath).with_name(
        "kit.exe" if KPlatform == "win32" else "kit"
    )
    ScriptPath = RootPath / "re/automation/CatalogueReader/Acceptance.py"
    Result = RunProcess(
        (KPythonPath, str(ScriptPath), str(RootPath), str(TmpPath), str(Launcher)),
        cwd=TmpPath,
        capture_output=True,
        text=True,
        check=False,
        timeout=660,
    )
    assert Result.returncode == 0, Result.stderr or Result.stdout
    Report = DecodeJson(Result.stdout)
    assert Report["pid"] > 0 and Report["reader_initializations"] == 1
    assert Report["requests"] == Report["completed"] >= 2
    assert Report["returncode"] == 0
