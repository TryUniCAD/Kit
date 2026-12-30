from json import loads as LoadJson
from pathlib import Path as FilePath
from shutil import which as FindProgram
from subprocess import run as RunProcess
from sysconfig import get_path as GetConfigPath

from pytest import mark as TestMark

from convert.Formats.Fusion.DocumentCodec.EmitDocument import EmitDocument
from convert.Formats.Fusion.DocumentCodec.Model.DocumentSpec import DocumentSpec
from interchange.document.Models.DocumentModel import CadDocument
from tests.Convert.Commands.CliProcess import CliProcess


# users must be able to retry a refused conversion without replacing either original file
@TestMark.parametrize(
    "FileName,Arguments,ErrorType,Reason",
    (
        ("existing.json", (), "FileExistsError", "existing.json"),
        ("existing.unknown", ("--json",), "ValueError", "no writer supports"),
        (
            "existing.json",
            ("--to", "missing.writer", "--json"),
            "AdapterNotFoundError",
            "no writer registered for missing.writer",
        ),
        (
            "existing.unknown",
            ("--to", "interchange.json", "--overwrite"),
            "AdapterNotFoundError",
            "interchange.json does not support the destination",
        ),
    ),
)
def TestCliRecovery(
    FileName: str,
    Arguments: tuple[str, ...],
    ErrorType: str,
    Reason: str,
    TmpPath: FilePath,
) -> None:
    Console = FindProgram("kit", path=GetConfigPath("scripts"))
    assert Console is not None
    Source = TmpPath / "design.f3d"
    Original = EmitDocument(
        DocumentSpec(
            "Recovery", "length", 12.0, ProfileKind="rectangle", ConstrainRectangle=True
        )
    )
    _ = Source.write_bytes(Original)
    Existing = TmpPath / FileName
    Previous = b"keep this output\x00\xff"
    _ = Existing.write_bytes(Previous)
    Refusal = RunProcess(
        (Console, "convert", Source.name, Existing.name, *Arguments),
        cwd=TmpPath,
        capture_output=True,
        text=True,
        timeout=90,
    )
    assert Refusal.returncode == 1 and Refusal.stdout == ""
    Error = LoadJson(Refusal.stderr)
    assert set(Error) == {"error", "message"} and Error["error"] == ErrorType
    assert Reason in Error["message"] and "--overwrite" not in Error["message"]
    if ErrorType == "FileExistsError":
        assert "unused destination path" in Error["message"]
    else:
        assert "kit formats" in Error["message"] and "--to FORMAT" in Error["message"]
    assert Source.read_bytes() == Original and Existing.read_bytes() == Previous
    Target = TmpPath / "recovered.json"
    Retry = RunProcess(
        (
            Console,
            "convert",
            Source.name,
            Target.name,
            "--to",
            "interchange.json",
            "--json",
        ),
        cwd=TmpPath,
        capture_output=True,
        text=True,
        timeout=90,
    )
    assert Retry.returncode == 0 and Retry.stderr == "", Retry.stderr
    Report = LoadJson(Retry.stdout)
    assert Report["source_format"] == "fusion.f3d"
    assert Report["destination_format"] == "interchange.json"
    assert Report["bytes_written"] == Target.stat().st_size and Report["dropped"] == []
    assert (
        CadDocument.from_json(Target.read_text(encoding="utf-8")).Source.FormatId
        == "fusion.f3d"
    )
    assert Source.read_bytes() == Original and Existing.read_bytes() == Previous
    assert set(TmpPath.iterdir()) == {Source, Existing, Target}


# reader lookup shares the writer exception type but changing the destination cannot fix it
def TestReaderError(TmpPath: FilePath) -> None:
    Source = TmpPath / "design.json"
    _ = Source.write_bytes(b"{}")
    Result = CliProcess(
        TmpPath,
        "convert",
        Source.name,
        "new.json",
        "--from",
        "missing.reader",
        "--json",
    )
    assert Result.returncode == 1 and Result.stdout == ""
    assert LoadJson(Result.stderr) == {
        "error": "AdapterNotFoundError",
        "message": "no reader registered for missing.reader",
    }
    assert list(TmpPath.iterdir()) == [Source] and Source.read_bytes() == b"{}"
