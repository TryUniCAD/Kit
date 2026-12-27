from copy import deepcopy as DeepCopy
from pathlib import Path as FilePath

from pytest import mark as TestMark

from tests.Research.Planning.Progress.MakeSnapshot import MakeSnapshot
from tests.Research.Planning.Progress.RunProgress import RunProgress


# rejected project inputs must never replace a previously successful generated snapshot
@TestMark.parametrize("FailureName", ["Evidence", "Duplicate", "Inventory", "Unknown"])
def CheckRejection(TmpPath: FilePath, FailureName: str) -> None:
    Snapshot = MakeSnapshot()
    Process = RunProgress(TmpPath, Snapshot)
    assert Process.returncode == 0, Process.stderr
    OutputPath = TmpPath / "Output/Progress.json"
    BeforeBytes = OutputPath.read_bytes()
    if FailureName == "Evidence":
        Snapshot["Items"][3]["fieldValues"]["nodes"][-1]["text"] = "unverified"
    elif FailureName == "Duplicate":
        Duplicate = DeepCopy(Snapshot["Items"][0])
        Duplicate["fieldValues"]["nodes"][-1]["text"] = "Done"
        Snapshot["Items"].append(Duplicate)
    elif FailureName == "Inventory":
        Snapshot["Items"] = Snapshot["Items"][:4]
    else:
        Snapshot["Items"][3]["fieldValues"]["nodes"][-2]["text"] = "almost verified"
    Process = RunProgress(TmpPath, Snapshot)
    assert Process.returncode != 0
    assert OutputPath.read_bytes() == BeforeBytes
