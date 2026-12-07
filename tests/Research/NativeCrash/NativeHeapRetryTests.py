from pathlib import Path as FilePath
from subprocess import run as RunProcess
import sys as System

from pytest import mark as TestMark


# owned fatal exit handling must cross real windows process and cleanup boundaries
@TestMark.skipif(System.platform != "win32", reason="Windows owned process exit codes")
def CheckCrashRetry(TmpPath: FilePath) -> None:
    RootValue = FilePath(__file__).resolve().parents[3]
    Outcome = RunProcess(
        [
            System.executable,
            "-B",
            str(
                RootValue
                / "re/automation/Acceptance/NativeHeapFailure20261207/RunProof.py"
            ),
            str(TmpPath / "Proof"),
        ],
        cwd=RootValue,
        capture_output=True,
        text=True,
        check=False,
        timeout=120,
    )
    assert Outcome.returncode == 0, Outcome.stdout + Outcome.stderr
