from os import environ as ProcessEnv, name as SystemName
from pathlib import Path as FilePath
from shutil import which as FindProgram
from subprocess import run as RunProcess
from sys import executable as PythonExe

from tests.Convert.Runtime.RuntimeRules import KRootPath
from tests.Convert.Runtime.WheelBuild import BuildWheel


# the locked runtime dependencies let the fresh wheel install work without index access
def InstallWheel(TmpPath: FilePath) -> tuple[FilePath, FilePath]:
    UvPath = FindProgram("uv")
    assert UvPath is not None
    Environment = TmpPath / "environment"
    Scripts = Environment / ("Scripts" if SystemName == "nt" else "bin")
    Python = Scripts / ("python.exe" if SystemName == "nt" else "python")
    Console = Scripts / ("kit.exe" if SystemName == "nt" else "kit")
    Settings = {
        EnvName: Value
        for EnvName, Value in ProcessEnv.items()
        if EnvName == "UV_CACHE_DIR"
        or not EnvName.startswith(("UV_", "PYTHON", "VIRTUAL_ENV"))
    }
    Settings["UV_PROJECT_ENVIRONMENT"] = str(Environment)
    for Arguments in (
        (
            "sync",
            "--frozen",
            "--no-default-groups",
            "--no-install-project",
            "--python",
            PythonExe,
        ),
        (
            "pip",
            "install",
            "--no-index",
            "--python",
            str(Python),
            str(BuildWheel(TmpPath)),
        ),
        ("pip", "check", "--python", str(Python)),
    ):
        Result = RunProcess(
            (UvPath, "--offline", "--no-config", "--no-python-downloads", *Arguments),
            cwd=KRootPath,
            env=Settings,
            capture_output=True,
            text=True,
            timeout=120,
        )
        assert Result.returncode == 0, Result.stdout + Result.stderr
    return Python, Console
