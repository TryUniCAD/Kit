from pathlib import Path as FilePath
from subprocess import run as RunProcess
from sys import executable as PythonExe

from tests.Research.SupervisorClient import KRepoRoot


# real controller receipts and native source bytes must survive scoped replay reuse
def CheckRetained(TmpPath: FilePath) -> None:
    Process = RunProcess(
        [
            PythonExe,
            "-B",
            str(KRepoRoot / "re/automation/Acceptance/SelectiveReplay/VerifyReplay.py"),
            str(TmpPath),
        ],
        cwd=KRepoRoot,
        capture_output=True,
        text=True,
        timeout=180,
        check=False,
    )
    assert Process.returncode == 0, Process.stdout + Process.stderr
    assert '"native_recaptures": 0' in Process.stdout
