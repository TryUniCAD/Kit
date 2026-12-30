from json import loads as LoadJson
from pathlib import Path as FilePath
from shutil import copyfile as CopyFile
from sys import version_info as KPythonVersion

from tests.Convert.Runtime.InstallWheel import InstallWheel
from tests.Convert.Runtime.RunInstalled import RunInstalled
from tests.Convert.Runtime.RuntimeRules import KRootPath
from tests.Convert.Runtime.VerifyModel import VerifyModel


# the first conversion must preserve both files across refusal and produce inspectable model data
def CheckFirstModel(TmpPath: FilePath) -> None:
    _, Console = InstallWheel(TmpPath)
    Folder = TmpPath / "first conversion"
    Folder.mkdir()
    Sample = KRootPath / "re/Fusion/WriterMeasurement/edited.f3d"
    Source = CopyFile(Sample, Folder / Sample.name)
    (Reader,) = LoadJson(RunInstalled(Folder, Console, "formats", "f3d", "--json"))
    (Writer,) = LoadJson(
        RunInstalled(Folder, Console, "formats", "interchange.json", "--json")
    )
    assert Reader["read"] is True and Reader["format"] == "fusion.f3d"
    assert Writer["format"] == "interchange.json"
    assert Writer["write"] is True and ".json" in Writer["extensions"]
    Target = Folder / "Box.json"
    Request = ("convert", Source.name, Target.name, "--json")
    if KPythonVersion < (3, 14):
        Failure = LoadJson(RunInstalled(Folder, Console, *Request, Refused=True))
        assert "requires Python 3.14" in Failure["message"]
        assert not Target.exists() and Source.read_bytes() == Sample.read_bytes()
        return
    Original = VerifyModel(
        Console, Sample, Target, RunInstalled(Folder, Console, *Request)
    )
    Refusal = LoadJson(RunInstalled(Folder, Console, *Request, Refused=True))
    assert Refusal["error"] == "FileExistsError"
    assert "unused destination path" in Refusal["message"]
    assert (
        Target.read_bytes() == Original and Source.read_bytes() == Sample.read_bytes()
    )
    _ = RunInstalled(Folder, Console, "convert", Source.name, "Another.json", "--json")
    assert (Folder / "Another.json").read_bytes() == Target.read_bytes() == Original
    assert Source.read_bytes() == Sample.read_bytes()
