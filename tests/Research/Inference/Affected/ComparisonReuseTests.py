from pathlib import Path as FilePath
from subprocess import run as RunProcess
from sys import executable as PythonExe

from tests.Research.SupervisorClient import KRepoRoot


# controller accepted comparisons must preserve uncached semantics while carrying fresh execution custody
def CheckReuse(TmpPath: FilePath) -> None:
    Process = RunProcess(
        [
            PythonExe,
            "-B",
            str(
                KRepoRoot
                / "re/automation/Acceptance/AffectedReplay/VerifyComparison.py"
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
    assert '"unchanged_full_document_parity": true' in Process.stdout
