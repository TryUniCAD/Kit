from json import loads as LoadJson
from pathlib import Path as FilePath

from pytest import mark as TestMark

from tests.CliResearch.Defaults.PresetFiles import PresetFiles
from tests.CliResearch.Defaults.ShortcutCli import ShortcutCli


# the actual programme must preserve automatic admission and explicit ceilings across the installed launcher boundary
@TestMark.parametrize(
    "WorkerArgs",
    (
        (),
        (
            "--workers",
            "3",
            "--builder-workers",
            "2",
            "--writer-workers",
            "4",
            "--comparison-workers",
            "5",
        ),
        (
            "--workers=3",
            "--builder-workers=2",
            "--writer-workers=4",
            "--comparison-workers=5",
        ),
    ),
)
def CheckWorkerArgs(TmpPath: FilePath, WorkerArgs: tuple[str, ...]) -> None:
    ConfigPath, Checkout = PresetFiles(TmpPath)
    SourceRoot = FilePath(__file__).resolve().parents[3]
    ScriptPath = Checkout / "re/automation/EncoderRoundTrip/Programme.py"
    ScriptPath.parent.mkdir()
    for SourceName in (
        "re/automation/EncoderRoundTrip/Programme.py",
        "re/automation/RuntimeMetadata.py",
        "pyproject.toml",
        "uv.lock",
    ):
        _ = (Checkout / SourceName).write_bytes((SourceRoot / SourceName).read_bytes())
    _ = ScriptPath.with_name("Command.py").write_bytes(
        FilePath(__file__)
        .with_name("WorkerArgsSink.py")
        .read_bytes()
        .replace(b"MainEntry", b"main")
    )
    Reply = ShortcutCli(
        TmpPath,
        ConfigPath,
        "run",
        "--root",
        str(Checkout),
        "solidworks",
        "--source",
        "source.SLDPRT",
        "--depth-mm",
        "4",
        *WorkerArgs,
    )
    assert Reply.returncode == 7, Reply.stderr
    Forwarded = LoadJson(Reply.stdout)
    WorkerFlags = {
        "--workers",
        "--builder-workers",
        "--writer-workers",
        "--comparison-workers",
    }
    Selected = [Value for Value in Forwarded if Value.split("=", 1)[0] in WorkerFlags]
    assert Selected == [Value for Value in WorkerArgs if Value.startswith("--")]
    if WorkerArgs:
        Offset = Forwarded.index(WorkerArgs[0])
        assert Forwarded[Offset : Offset + len(WorkerArgs)] == list(WorkerArgs)
