from pathlib import Path as FilePath
from subprocess import run as RunProcess
from sys import executable as PythonExe

from tests.Research.SupervisorClient import KRepoRoot


# real receipt persistence must retain three workers before a separately recorded serial incident
def CheckHostLadder(TmpPath: FilePath) -> None:
    Process = RunProcess(
        [
            PythonExe,
            "-B",
            str(
                KRepoRoot / "re/automation/Operations/CaptureGuard/CheckParallelHost.py"
            ),
            str(TmpPath / "HostLadder"),
        ],
        capture_output=True,
        text=True,
        check=False,
        timeout=30,
    )
    assert Process.returncode == 0, Process.stdout + Process.stderr
    assert "five to three to incident one" in Process.stdout


# capture admission must preserve decoder progress and stop native claims at durable batch boundaries
def CheckCaptureAutoGate(TmpPath: FilePath) -> None:
    Process = RunProcess(
        [
            PythonExe,
            "-B",
            str(KRepoRoot / "re/automation/Operations/CaptureGuard/CheckAutoGate.py"),
            str(TmpPath / "CaptureGate"),
        ],
        capture_output=True,
        text=True,
        check=False,
        timeout=120,
    )
    assert Process.returncode == 0, Process.stdout + Process.stderr
    assert "passed subprocess/filesystem admission" in Process.stdout
