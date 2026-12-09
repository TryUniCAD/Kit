# corpus process artifacts must remain outside source and live programme stores
from pathlib import Path as FilePath
from subprocess import run as RunProcess
from sys import executable as PythonExe

from tests.CliResearch.ResearchRoot import ResearchRoot


# a later measured corpus must retain its old charge and publish a distinct usable intake
def CheckSupplement(TmpPath: FilePath) -> None:
    # the exact candidate owns both deterministic replays and supplemental validation
    RootPath = ResearchRoot()
    # the real process exercises the source-bound public component boundary
    _ = RunProcess([PythonExe, str(RootPath / "re/automation/Investigator/SupplementSmoke.py"),
                    str(TmpPath / "SupplementFlow")], cwd=RootPath, check=True, timeout=300)
