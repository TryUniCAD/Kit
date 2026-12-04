from json import loads as DecodeJson
from pathlib import Path as FilePath
from subprocess import run as RunProcess
from sys import executable as PythonPath

from pytest import mark as TestMark

from tests.CliResearch.ResearchRoot import ResearchRoot


# the session consumer must own the real interpreter through normal and interrupted shutdown
@TestMark.parametrize("Interrupt", (False, True))
def CheckClient(TmpPath: FilePath, Interrupt: bool) -> None:
    RootPath = ResearchRoot()
    ScriptPath = RootPath / "re/automation/ReaderSessionFixtures/ClientScenario.py"
    Arguments = (
        str(PythonPath),
        "-B",
        str(ScriptPath),
        str(RootPath),
        str(TmpPath),
        *(("--interrupt",) if Interrupt else ()),
    )
    Result = RunProcess(
        Arguments,
        cwd=TmpPath,
        capture_output=True,
        text=True,
        check=False,
        timeout=120,
    )
    assert Result.returncode == 0, Result.stderr or Result.stdout
    Report = DecodeJson(Result.stdout)
    assert Report["pid"] > 0 and Report["reader_initializations"] == 1
    assert Report["exit"] == 0 and Report["parent_cleanup"] is True
    assert Report["requests"] == (0 if Interrupt else 3)


# a nonreading owned process must not hold its parent in a full stdin pipe
def CheckWriteDelay(TmpPath: FilePath) -> None:
    RootPath = ResearchRoot()
    ScriptPath = (
        RootPath / "re/automation/ReaderSessionFixtures/StalledClientScenario.py"
    )
    Result = RunProcess(
        (str(PythonPath), "-B", str(ScriptPath), str(TmpPath)),
        cwd=TmpPath,
        capture_output=True,
        text=True,
        check=False,
        timeout=30,
    )
    assert Result.returncode == 0, Result.stderr or Result.stdout
    Report = DecodeJson(Result.stdout)
    assert Report["pid"] > 0 and Report["elapsed_seconds"] < 10
    assert Report["exit"] != 0 and Report["parent_cleanup"] is True
