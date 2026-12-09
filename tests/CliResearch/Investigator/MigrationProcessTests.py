# checkpoint process artifacts must remain outside source and live programme stores
from pathlib import Path as FilePath
from subprocess import run as RunProcess
from sys import executable as PythonExe

from tests.CliResearch.ResearchRoot import ResearchRoot


# a gracefully sealed checkpoint must survive an interrupted authenticated controller switch
def CheckControllerMigration(TmpPath: FilePath) -> None:
    # candidate control code retains the original native executor and sealed artifacts
    RootPath = ResearchRoot()
    # independently authored native peers exercise actual pause and resume processes
    _ = RunProcess([PythonExe, str(RootPath / "re/automation/Investigator/QueueSmoke.py"),
                    "--directory", str(TmpPath / "MigrationFlow"), "--helpers",
                    str(FilePath(__file__).resolve().parents[1] / "CatalogueReplay"), "--migration"],
                   cwd=RootPath, check=True, timeout=300)
