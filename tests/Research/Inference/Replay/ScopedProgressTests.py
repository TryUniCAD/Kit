from pathlib import Path as FilePath
from subprocess import run as RunProcess
from sys import executable as PythonExe

from pytest import mark

from tests.Research.SupervisorClient import KRepoRoot


# blocked scope receipts must leave independent controller jobs runnable without spending dependent attempts
@mark.parametrize("ModeValue", ("blocked", "exhausted"))
def CheckProgress(TmpPath: FilePath, ModeValue: str) -> None:
    Process = RunProcess(
        [
            PythonExe,
            "-B",
            str(KRepoRoot / "re/automation/Acceptance/SelectiveReplay/VerifyScopes.py"),
            str(TmpPath),
            ModeValue,
        ],
        cwd=KRepoRoot,
        capture_output=True,
        text=True,
        timeout=150,
        check=False,
    )
    assert Process.returncode == 0, Process.stdout + Process.stderr
    assert '"blocked_dependents_untouched": true' in Process.stdout
