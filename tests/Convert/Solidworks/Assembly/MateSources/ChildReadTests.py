from json import loads as LoadRecord
from pathlib import Path as FilePath
from subprocess import run as RunProcess
from sys import executable as PythonExe

from tests.Convert.Solidworks.Assembly.NestedInputs import KFolder, KPinList


# the linked document and the parent mate list must come from one open of the pinned child
def TestChildRead(TmpPath: FilePath) -> None:
    (Parent, ParentHash), (Child, ChildHash) = KPinList
    Script = FilePath(__file__).with_name("ChildProcess.py")
    Result = RunProcess(
        [PythonExe, "-B", str(Script), str(KFolder / Parent), str(KFolder / Child)],
        cwd=TmpPath,
        capture_output=True,
        text=True,
        check=False,
        timeout=120,
    )
    assert Result.returncode == 0, Result.stderr
    assert LoadRecord(Result.stdout) == {
        "opens": 1,
        "parent": ParentHash,
        "child": ChildHash,
        "parent_counts": [124, 288],
        "child_counts": [3, 6],
    }
