from json import loads as DecodeJson
from pathlib import Path as FilePath
from subprocess import run as RunProcess
from sys import executable as KPythonPath

from tests.CliResearch.ResearchRoot import ResearchRoot


# paused and abandoned claims cannot keep a reader busy or publish a stale result
def CheckClaim(TmpPath: FilePath) -> None:
    RootPath = ResearchRoot()
    ScriptPath = RootPath / "re/automation/ReaderSessionFixtures/ClaimScenario.py"
    Result = RunProcess(
        (KPythonPath, "-B", str(ScriptPath), str(TmpPath)),
        cwd=TmpPath,
        capture_output=True,
        text=True,
        check=False,
        timeout=120,
    )
    assert Result.returncode == 0, Result.stderr or Result.stdout
    Report = DecodeJson(Result.stdout)
    assert Report["cancelled"] > 0 and Report["resumed"] > 0
    assert Report["shutdown"] == 0
