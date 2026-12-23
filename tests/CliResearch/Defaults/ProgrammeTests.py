from json import loads as LoadJson
from pathlib import Path as FilePath

from pytest import mark as TestMark

from tests.CliResearch.Defaults.PresetFiles import PresetFiles
from tests.CliResearch.Defaults.ShortcutCli import ShortcutCli


# the installed command must pass programme arguments to a trusted downstream process
@TestMark.parametrize(
    ("Arguments", "ExplicitRoot"),
    (
        ((), True),
        (("--catalogue", "catalog.json", "--directory", "test output"), True),
        (
            (
                "--programme",
                "--catalogue",
                "catalog.json",
                "--directory",
                "test output",
            ),
            True,
        ),
        (("--programme", "--directory", "test output", "--pause"), True),
        (("--directory", "test output", "--stop"), False),
        (
            (
                "--source=source part.sldprt",
                "--depth-mm",
                "4",
                "--output",
                "test output",
            ),
            True,
        ),
    ),
)
def CheckProgramme(
    TmpPath: FilePath, Arguments: tuple[str, ...], ExplicitRoot: bool
) -> None:
    ConfigPath, Checkout = PresetFiles(TmpPath)
    ScriptPath = Checkout / "re/automation/EncoderRoundTrip/Programme.py"
    ScriptPath.parent.mkdir()
    _ = ScriptPath.write_text(
        "import json, sys\nprint(json.dumps(sys.argv[1:]))\nraise SystemExit(7)\n",
        encoding="utf-8",
    )
    RootArgs = ("--root", str(Checkout)) if ExplicitRoot else ()
    Reply = ShortcutCli(TmpPath, ConfigPath, "run", *RootArgs, "solidworks", *Arguments)
    assert Reply.returncode == 7, Reply.stderr
    assert LoadJson(Reply.stdout) == ["--root", str(Checkout), *Arguments]


# older trusted checkouts retain their catalogue parser and receive their original arguments
def CheckOldRouter(TmpPath: FilePath) -> None:
    ConfigPath, Checkout = PresetFiles(TmpPath)
    ScriptPath = Checkout / "re/automation/InferenceGrid/RunFeatureCatalogue.py"
    _ = ScriptPath.write_text(
        "import json, sys\nprint(json.dumps(sys.argv[1:]))\nraise SystemExit(7)\n",
        encoding="utf-8",
    )
    Arguments = ("--source", "legacy sample", "--depth-mm", "4")
    Reply = ShortcutCli(
        TmpPath, ConfigPath, "run", "--root", str(Checkout), "solidworks", *Arguments
    )
    assert Reply.returncode == 7, Reply.stderr
    assert LoadJson(Reply.stdout) == [*Arguments, "--batch-format", "solidworks"]
