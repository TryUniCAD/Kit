from os import environ as ProcessEnv
from pathlib import Path as FilePath
from subprocess import run as RunProcess


# the installed launcher must not inherit editable checkout paths from the suite
def RunInstalled(
    WorkPath: FilePath, Program: FilePath, *Arguments: str, Refused: bool = False
) -> str:
    Settings = {
        EnvName: Value
        for EnvName, Value in ProcessEnv.items()
        if not EnvName.startswith("PYTHON") and EnvName != "VIRTUAL_ENV"
    }
    Result = RunProcess(
        (Program, *Arguments),
        cwd=WorkPath,
        env={**Settings, "PYTHONNOUSERSITE": "1", "PYTHONSAFEPATH": "1"},
        capture_output=True,
        text=True,
        timeout=90,
    )
    if Refused:
        assert Result.returncode == 1, Result.stdout + Result.stderr
        assert Result.stdout == ""
        return Result.stderr
    assert Result.returncode == 0, Result.stdout + Result.stderr
    assert Result.stderr == ""
    return Result.stdout
