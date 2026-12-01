from pathlib import Path as FilePath
from subprocess import CompletedProcess, run as RunProcess
from sys import executable as KPythonPath


# both public module entry points must cross the actual interpreter process boundary
def RunPrepCli(
    Directory: FilePath, ModuleName: str, *Arguments: str
) -> CompletedProcess[str]:
    return RunProcess(
        (KPythonPath, "-m", ModuleName, "prepare-fusion", *Arguments),
        cwd=Directory,
        check=False,
        capture_output=True,
        text=True,
        timeout=90,
    )
