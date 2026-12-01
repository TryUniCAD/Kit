from pathlib import Path as FilePath
from subprocess import CompletedProcess, run as RunProcess
from sys import executable as KPythonPath


# publication and conversion must cross the actual public command line boundary
def RunSpanCli(
    Directory: FilePath, ModuleName: str, *Arguments: str
) -> CompletedProcess[str]:
    return RunProcess(
        (KPythonPath, "-m", ModuleName, *Arguments),
        cwd=Directory,
        check=False,
        capture_output=True,
        text=True,
        timeout=90,
    )
