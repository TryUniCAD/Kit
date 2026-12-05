from pathlib import Path as FilePath
from subprocess import run as RunProcess
from sys import executable as PythonExe


# unbound recipes and reused artifact directories must fail before native execution
def CheckRefusals(TmpPath: FilePath) -> None:
    SourceRoot = FilePath(__file__).resolve().parents[5]
    ScriptPath = (
        SourceRoot
        / "re/automation/CaptureTools/Catalogue/SolidWorks/Reference/RunReference.py"
    )
    OutputPath = TmpPath / "Capture"
    Rejected = RunProcess(
        [
            PythonExe,
            str(ScriptPath),
            "prepare",
            "--output",
            str(OutputPath),
            "--recipe",
            "unbound",
        ],
        cwd=SourceRoot,
        capture_output=True,
        text=True,
        timeout=60,
        check=False,
    )
    assert Rejected.returncode != 0 and not OutputPath.exists()
    assert "unique bound reference recipes" in Rejected.stderr
    OutputPath.mkdir()
    Preserved = OutputPath / "Preserved.txt"
    _ = Preserved.write_text("existing evidence", encoding="utf-8")
    Repeated = RunProcess(
        [
            PythonExe,
            str(ScriptPath),
            "prepare",
            "--output",
            str(OutputPath),
            "--recipe",
            "plane-offset",
        ],
        cwd=SourceRoot,
        capture_output=True,
        text=True,
        timeout=60,
        check=False,
    )
    assert Repeated.returncode != 0
    assert "new output directory" in Repeated.stderr
    assert Preserved.read_text(encoding="utf-8") == "existing evidence"
