from pathlib import Path as FilePath
from subprocess import run as RunProcess
from sys import executable as KPythonPath

from tests.CliResearch.Comparison.CompareFolders import CompareFolders


# implicit document discovery must reject inputs beyond the operator working directory before reading them
def CheckOutside(TmpPath: FilePath) -> None:
    First, Second = CompareFolders(TmpPath)
    Working = TmpPath / "Working"
    Working.mkdir()
    Before = (First / "Part.json").read_bytes()
    Reply = RunProcess(
        (KPythonPath, "-m", "KitCli", "compare", str(First), str(Second)),
        cwd=Working,
        capture_output=True,
        text=True,
        timeout=30,
        check=False,
    )
    assert Reply.returncode == 1, Reply.stderr
    assert "path escapes trusted root" in Reply.stderr
    assert (First / "Part.json").read_bytes() == Before
