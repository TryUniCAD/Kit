# process artifacts must remain outside source and retained live investigator stores
from pathlib import Path as FilePath

from subprocess import run as RunProcess
from sys import executable as PythonExe

from tests.CliResearch.ResearchRoot import ResearchRoot


# the real cli must acquire corpus receipts retry through a provider process and preserve reservations across restart
def CheckRepairLoop(TmpPath: FilePath) -> None:
    # the candidate checkout supplies both deterministic readers and the typed investigator broker
    RootPath = ResearchRoot()
    # independently authored provider protocol peers verify the evidence boundary without cloud or native calls
    _ = RunProcess(
        [
            PythonExe,
            str(RootPath / "re/automation/Investigator/RepairSmoke.py"),
            "--directory",
            str(TmpPath / "RepairLoop"),
        ],
        cwd=RootPath,
        check=True,
        timeout=900,
    )
