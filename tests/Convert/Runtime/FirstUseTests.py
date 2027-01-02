from hashlib import sha256 as ShaDigest
from json import loads as LoadJson
from pathlib import Path as FilePath
from shutil import copyfile as CopyFile

from tests.Convert.Runtime.InstallWheel import InstallWheel
from tests.Convert.Runtime.RunInstalled import RunInstalled
from tests.Convert.Runtime.RuntimeRules import KRootPath

# matching versions alone would miss imports from an unrelated checkout
KCheckImports = """from importlib.metadata import distribution
from importlib.util import find_spec
from pathlib import Path
from sys import argv, prefix
from convert import convert
import interchange

package = distribution("unicad-kit")
assert Path(prefix).resolve() == Path(argv[1]).resolve(), prefix
assert package.entry_points["convert"].load() is convert
for name in ("convert", "interchange", "KitCli"):
    origin = Path(find_spec(name).origin).resolve()
    assert origin.is_relative_to(Path(prefix).resolve()), origin
    assert origin == package.locate_file(name + "/__init__.py").resolve(), origin
print(package.version)
"""


# new users need the documented script and installed console to agree on saved data
def CheckFirstUse(TmpPath: FilePath) -> None:
    Python, Console = InstallWheel(TmpPath)
    WorkPath = TmpPath / "first use"
    WorkPath.mkdir()
    Version = RunInstalled(
        WorkPath, Python, "-I", "-c", KCheckImports, str(Python.parent.parent)
    )
    assert RunInstalled(WorkPath, Console, "--version") == Version
    assert "interchange.json" in RunInstalled(WorkPath, Console, "formats")
    Sample = CopyFile(
        KRootPath / "Documentation/Examples/FirstUse.py", WorkPath / "FirstUse.py"
    )
    Output = RunInstalled(WorkPath, Python, "-I", Sample.name)
    Target = WorkPath / "Width.json"
    Original = Target.read_bytes()
    assert Output.splitlines() == [
        "interchange.json -> interchange.json",
        f"{Target.resolve()} {len(Original)} bytes",
        "configurations native",
        "parameters native",
        "Width 25.0 mm",
    ]
    _ = RunInstalled(WorkPath, Console, "decode", Target.name, "-o", "Inspection.json")
    Report = LoadJson((WorkPath / "Inspection.json").read_bytes())
    assert Report["kind"] == "kit.decode"
    assert Report["layer"] == "neutral" and Report["partial"] is False
    Document = Report["document"]
    assert Target.read_bytes() == Original and Document == LoadJson(Original)
    assert Document["source"]["sha256"] == ShaDigest(Sample.read_bytes()).hexdigest()
    (Config,) = Document["configurations"]["$tuple"]
    assert Config["name"] == "Default" and Config["active"] is True
    (Width,) = Document["parameters"]["$tuple"]
    assert Width["name"] == "Width"
    assert Width["value"]["kind"]["value"] == "length"
    assert Width["value"]["value"] == 25.0 and Width["value"]["unit"] == "mm"
