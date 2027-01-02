from hashlib import sha256 as ShaDigest
from json import loads as LoadJson
from pathlib import Path as FilePath

from tests.Convert.Runtime.RunInstalled import RunInstalled


# the report and independent inspection must describe the same saved model before a retry
def VerifyModel(
    Console: FilePath, Sample: FilePath, Target: FilePath, Response: str
) -> bytes:
    Report = LoadJson(Response)
    Original = Target.read_bytes()
    assert Report["source_format"] == "fusion.f3d"
    assert Report["destination_format"] == "interchange.json"
    assert FilePath(Report["path"]).resolve() == Target.resolve()
    assert Report["bytes_written"] == len(Original) > 0
    assert Report["requirements"] == [] and Report["dropped"] == []
    assert {Entry["mode"] for Entry in Report["transfers"]} == {"native"}
    assert "Writer evidence only" in Report["acceptance"]
    _ = RunInstalled(Target.parent, Console, "decode", Target.name, "-o", "View.json")
    Inspection = LoadJson((Target.parent / "View.json").read_bytes())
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
    assert Target.read_bytes() == Original
    return Original
