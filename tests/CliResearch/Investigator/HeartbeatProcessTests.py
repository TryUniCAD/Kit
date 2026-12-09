from pathlib import Path as FilePath
from subprocess import run as RunProcess
from sys import executable as PythonExe

from tests.CliResearch.ResearchRoot import ResearchRoot


# native ownership must remain renewed during a single slow controller exchange
def CheckHeartbeat(TmpPath: FilePath) -> None:
    RootPath = ResearchRoot()
    _ = RunProcess(
        [
            PythonExe,
            str(RootPath / "re/automation/Investigator/HeartbeatSmoke.py"),
            str(TmpPath / "HeartbeatFlow"),
            str(FilePath(__file__).resolve().parents[3]),
        ],
        cwd=RootPath,
        check=True,
        timeout=180,
    )
