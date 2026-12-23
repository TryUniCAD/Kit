from json import loads as LoadJson
from os import environ as KEnvironment
from pathlib import Path as FilePath
from subprocess import run as RunProcess
from sys import executable as KPythonPath

from pytest import mark as TestMark

from tests.CliResearch.Comparison.CompareFolders import CompareFolders


# mixed folder layouts must refuse implicit omissions while explicit selections preserve observed differences
@TestMark.parametrize("ExportName", ("Part.json", "receipt.json"))
@TestMark.parametrize("IsNested", (False, True))
@TestMark.parametrize("IsMissing", (False, True))
@TestMark.parametrize("HasPattern", (False, True))
def CheckMixedPair(
    TmpPath: FilePath,
    ExportName: str,
    IsNested: bool,
    IsMissing: bool,
    HasPattern: bool,
) -> None:
    First, Second = CompareFolders(TmpPath)
    SourceBytes = (First / "Part.json").read_bytes()
    for Folder in (First, Second):
        DocumentPath = Folder / "Nested" if IsNested else Folder
        DocumentPath.mkdir(exist_ok=True)
        _ = (DocumentPath / "document.json").write_bytes(SourceBytes)
        if ExportName != "Part.json":
            _ = (Folder / "Part.json").rename(Folder / ExportName)
    if IsMissing:
        (Second / ExportName).unlink()
    Before = {
        Entry: Entry.read_bytes()
        for Folder in (First, Second)
        for Entry in Folder.rglob("*.json")
    }
    OutputPath = TmpPath / "Comparison"
    Arguments = [
        KPythonPath,
        "-m",
        "KitCli",
        "compare",
        str(First),
        str(Second),
        "--output",
        str(OutputPath),
    ]
    if HasPattern:
        Arguments.extend(("--pattern", "*.json"))
    Reply = RunProcess(
        Arguments,
        cwd=TmpPath,
        env={**KEnvironment, "HOME": str(TmpPath), "USERPROFILE": str(TmpPath)},
        capture_output=True,
        text=True,
        timeout=90,
        check=False,
    )
    ExpectedCode = 2 if HasPattern and not IsMissing else 1
    assert Reply.returncode == ExpectedCode, Reply.stderr
    if HasPattern:
        Summary = LoadJson((OutputPath / "summary.json").read_bytes())
        assert Summary["pair_count"] == 2
    else:
        assert "supply --pattern explicitly" in Reply.stderr
        assert not OutputPath.exists()
    assert Before == {Entry: Entry.read_bytes() for Entry in Before}
