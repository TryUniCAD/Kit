from json import loads as LoadJson
from pathlib import Path as FilePath
from subprocess import run as RunProcess
from sys import executable as KPythonPath, platform as KPlatform
from typing import cast as CastValue


# the console script and both renderers must agree outside the checkout even when writer columns are optional
def ReadFormats(Directory: FilePath, *Selection: str) -> list[dict[str, object]]:
    Launcher = FilePath(KPythonPath).with_name(
        "kit.exe" if KPlatform == "win32" else "kit"
    )
    Machine, Table = (
        RunProcess(
            (Launcher, "formats", *Selection, *Options),
            cwd=Directory,
            capture_output=True,
            text=True,
            check=False,
            timeout=90,
        )
        for Options in (("--json",), ())
    )
    for Result in (Machine, Table):
        assert Result.returncode == 0, Result.stderr
        assert Result.stderr == ""
    assert not list(Directory.iterdir())
    Reports = CastValue(list[dict[str, object]], LoadJson(Machine.stdout))
    Header, *TableRows, Notice = Table.stdout.splitlines()
    assert (
        Notice
        == "Registry metadata only; feature, version and conversion acceptance require evidence."
    )
    Columns = Header.split("\t")
    assert len(Columns) == len(set(Columns))
    for Report, RowText in zip(Reports, TableRows, strict=True):
        Expected = {Field: Value for Field, Value in Report.items() if Field != "name"}
        if "write_extensions" in Columns:
            _ = Expected.setdefault("write_extensions", Report["extensions"])
            _ = Expected.setdefault("write_aliases", Report["aliases"])
        Values = (LoadJson(Value) for Value in RowText.split("\t"))
        Displayed = dict(zip(Columns, Values, strict=True))
        assert Displayed == Expected
        for FlagName in ("read", "write"):
            assert isinstance(Report[FlagName], bool)
            assert Displayed[FlagName] is Report[FlagName]
    return Reports
