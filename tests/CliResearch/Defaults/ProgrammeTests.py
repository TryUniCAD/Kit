from json import loads as LoadJson
from pathlib import Path as FilePath

from pytest import mark as TestMark

from tests.CliResearch.Defaults.PresetFiles import PresetFiles
from tests.CliResearch.Defaults.ShortcutCli import ShortcutCli


# the installed command must pass programme arguments to a trusted downstream process
@TestMark.parametrize(
    "Arguments",
    (
        ("--programme", "--catalogue", "catalog.json", "--directory", "test output"),
        ("--programme", "--directory", "test output", "--pause"),
        ("--source=source part.sldprt", "--depth-mm", "4", "--output", "test output"),
    ),
)
def CheckProgramme(TmpPath: FilePath, Arguments: tuple[str, ...]) -> None:
    ConfigPath, Checkout = PresetFiles(TmpPath)
    ScriptPath = Checkout / "re/automation/EncoderRoundTrip/Programme.py"
    ScriptPath.parent.mkdir()
    _ = ScriptPath.write_text(
        "import json, sys\n"
        "print(json.dumps(sys.argv[1:]))\n"
        "raise SystemExit(7)\n",
        encoding="utf-8",
    )
    Reply = ShortcutCli(
        TmpPath, ConfigPath, "run", "--root", str(Checkout), "solidworks", *Arguments
    )
    assert Reply.returncode == 7, Reply.stderr
    assert LoadJson(Reply.stdout) == ["--root", str(Checkout), *Arguments]
