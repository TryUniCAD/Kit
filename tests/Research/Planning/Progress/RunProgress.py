from json import dumps as EncodeJson
from pathlib import Path as FilePath
from subprocess import CompletedProcess as ProcessResult
from subprocess import run as RunProcess
from sys import executable as PythonExec
from tests.Research.Planning.Progress.MakeSnapshot import SnapshotData


# process execution covers serialization imports and output publication as one observable operation
def RunProgress(TmpPath: FilePath, Snapshot: SnapshotData) -> ProcessResult[str]:
    RootPath = FilePath(__file__).resolve().parents[4]
    InputPath = TmpPath / "Snapshot.json"
    _ = InputPath.write_text(EncodeJson(Snapshot), encoding="utf-8")
    return RunProcess(
        [
            PythonExec,
            str(RootPath / "re/automation/Planning/Progress/Build.py"),
            "--snapshot",
            str(InputPath),
            "--output",
            str(TmpPath / "Output"),
        ],
        capture_output=True,
        text=True,
        encoding="utf-8",
        check=False,
        timeout=30,
    )
