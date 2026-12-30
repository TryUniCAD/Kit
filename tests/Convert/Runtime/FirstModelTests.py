from hashlib import sha256 as ShaDigest
from json import loads as LoadJson
from pathlib import Path as FilePath
from shutil import copyfile as CopyFile
from sys import version_info as KPythonVersion

from tests.Convert.Runtime.InstallWheel import InstallWheel
from tests.Convert.Runtime.RunInstalled import RunInstalled
from tests.Convert.Runtime.RuntimeRules import KRootPath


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
    assert Writer["write"] is True and ".json" in Writer["extensions"]
    Target = Folder / "Box.json"
    Request = ("convert", Source.name, Target.name, "--json")
    if KPythonVersion < (3, 14):
        Failure = LoadJson(RunInstalled(Folder, Console, *Request, Refused=True))
        assert "requires Python 3.14" in Failure["message"]
        assert not Target.exists() and Source.read_bytes() == Sample.read_bytes()
        return
    Report = LoadJson(RunInstalled(Folder, Console, *Request))
    Original = Target.read_bytes()
    assert Report["source_format"] == Reader["format"]
    assert Report["destination_format"] == Writer["format"] == "interchange.json"
    assert FilePath(Report["path"]).resolve() == Target.resolve()
    assert Report["bytes_written"] == len(Original) > 0
    assert Report["requirements"] == [] and Report["dropped"] == []
    assert {Entry["mode"] for Entry in Report["transfers"]} == {"native"}
    assert "Writer evidence only" in Report["acceptance"]
    _ = RunInstalled(Folder, Console, "decode", Target.name, "-o", "View.json")
    Inspection = LoadJson((Folder / "View.json").read_bytes())
    assert Inspection["kind"] == "kit.decode" and Inspection["partial"] is False
    Document = Inspection["document"]
    assert Document == LoadJson(Original)
    assert Document["source"]["sha256"] == ShaDigest(Sample.read_bytes()).hexdigest()
    (Height,) = (
        Entry
        for Entry in Document["parameters"]["$tuple"]
        if Entry["name"] == "kitHeight"
    )
    assert Height["value"]["value"] == 22.6 and Height["value"]["unit"] == "mm"
    Refusal = LoadJson(RunInstalled(Folder, Console, *Request, Refused=True))
    assert Refusal["error"] == "FileExistsError"
    assert "unused destination path" in Refusal["message"]
    assert (
        Target.read_bytes() == Original and Source.read_bytes() == Sample.read_bytes()
    )
    _ = RunInstalled(Folder, Console, "convert", Source.name, "Another.json", "--json")
    assert (Folder / "Another.json").read_bytes() == Target.read_bytes() == Original
    assert Source.read_bytes() == Sample.read_bytes()
