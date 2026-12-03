from os import environ as ProcessEnv, pathsep as PathSeparator
from pathlib import Path as FilePath
from subprocess import run as RunProcess
from sys import executable as PythonBinary, version_info as PythonVersion

from pytest import mark as MarkTests


# optimized verification must execute the same saved fixture checks before announcing success
@MarkTests.skipif(
    PythonVersion < (3, 14), reason="native Fusion fixture requires ZIP Zstandard"
)
@MarkTests.parametrize("OptimizeFlag", ((), ("-O",)))
def TestFocusedProcess(OptimizeFlag: tuple[str, ...]) -> None:
    RepoRoot = FilePath(__file__).resolve().parents[3]
    StudyRoot = RepoRoot / "re/Fusion/Study"
    Process = RunProcess(
        [
            PythonBinary,
            *OptimizeFlag,
            str(StudyRoot / "Verification/FocusedRevolves.py"),
        ],
        cwd=StudyRoot,
        env={
            **ProcessEnv,
            "PYTHONPATH": PathSeparator.join((str(StudyRoot), str(RepoRoot / "src"))),
        },
        capture_output=True,
        text=True,
        check=False,
        timeout=120,
    )
    assert Process.returncode == 0, Process.stdout + Process.stderr
    assert "Verified 3 plane-limited Revolves" in Process.stdout
