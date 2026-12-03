from json import loads as DecodeJson
from pathlib import Path as FilePath
from subprocess import run as RunProcess
from sys import executable as PythonPath

from tests.CliResearch.ResearchRoot import ResearchRoot


# an owned reader must be measured before readiness and preserve the saved supervisor settings
def CheckBudget(TmpPath: FilePath) -> None:
    RootPath = ResearchRoot()
    ScriptPath = RootPath / "re/automation/ReaderSessionFixtures/BudgetScenario.py"
    Result = RunProcess(
        (PythonPath, "-B", str(ScriptPath), str(RootPath), str(TmpPath)),
        cwd=TmpPath,
        capture_output=True,
        text=True,
        check=False,
        timeout=120,
    )
    assert Result.returncode == 0, Result.stderr or Result.stdout
    Report = DecodeJson(Result.stdout)
    assert Report["pid"] > 0 and Report["peak_bytes"] > 0
    assert Report["normal_exit"] == 0 and Report["startup_refusal_exit"] != 0
    assert Report["combined_reserve_mib"] == 785 and Report["overflow_refused"]
    assert Report["saved_files_unchanged"]
