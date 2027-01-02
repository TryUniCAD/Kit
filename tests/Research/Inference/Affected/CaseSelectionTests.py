from pathlib import Path as FilePath
from subprocess import run as RunProcess
from sys import executable as PythonExe

from tests.Research.SupervisorClient import KRepoRoot


# accepted captures must admit prospective rules even when earlier decoding never produced a document
def CheckSelection(TmpPath: FilePath) -> None:
    Process = RunProcess(
        [
            PythonExe,
            "-B",
            str(
                KRepoRoot / "re/automation/Acceptance/AffectedReplay/VerifySelection.py"
            ),
            str(TmpPath),
        ],
        cwd=KRepoRoot,
        capture_output=True,
        text=True,
        timeout=180,
        check=False,
    )
    assert Process.returncode == 0, Process.stdout + Process.stderr
    assert '"failed_without_document_selected": true' in Process.stdout
