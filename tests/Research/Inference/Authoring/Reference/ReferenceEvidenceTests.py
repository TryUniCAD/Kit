from pathlib import Path as FilePath
from subprocess import run as RunProcess
from sys import executable as PythonExe


# preparation receipts must never substitute for missing native process and measurement evidence
def CheckEvidence(TmpPath: FilePath) -> None:
    SourceRoot = FilePath(__file__).resolve().parents[5]
    ScriptPath = (
        SourceRoot
        / "re/automation/CaptureTools/Catalogue/SolidWorks/Reference/RunReference.py"
    )
    OutputPath = TmpPath / "Capture"
    Prepared = RunProcess(
        [
            PythonExe,
            str(ScriptPath),
            "prepare",
            "--output",
            str(OutputPath),
            "--recipe",
            "plane-offset",
            "--case-index",
            "0",
        ],
        cwd=SourceRoot,
        capture_output=True,
        text=True,
        timeout=60,
        check=False,
    )
    assert Prepared.returncode == 0, Prepared.stderr
    Verified = RunProcess(
        [
            PythonExe,
            str(ScriptPath),
            "verify",
            "--output",
            str(OutputPath),
            "--frozen",
            str(OutputPath / "FrozenExpectations.json"),
        ],
        cwd=SourceRoot,
        capture_output=True,
        text=True,
        timeout=60,
        check=False,
    )
    assert Verified.returncode != 0 and "first-owner.json" in Verified.stderr
    assert not (OutputPath / "Verification.json").exists()
