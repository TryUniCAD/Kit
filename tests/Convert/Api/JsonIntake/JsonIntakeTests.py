from json import loads as LoadJson
from pathlib import Path as FilePath
from subprocess import run as RunProcess
from sys import executable as KPythonPath

from interchange.Payloads.PayloadRoles import PayloadRole
from tests.Convert.Api.JsonIntake.BuildIntake import BuildIntake
from tests.Convert.Commands.CliProcess import CliProcess


# filtered conversion must reach the same sdk admission boundary from a fresh python process
def CheckSdkIntake(TmpPath: FilePath) -> None:
    Result = RunProcess(
        (KPythonPath, "-m", "tests.Convert.Api.JsonIntake.RunSdkIntake", str(TmpPath)),
        cwd=FilePath(__file__).resolve().parents[4],
        check=False,
        capture_output=True,
        text=True,
        timeout=90,
    )
    assert Result.returncode == 0, Result.stderr


# ordinary cli conversion must still publish its clean control and refuse the full retained record
def CheckCliIntake(TmpPath: FilePath) -> None:
    Source = TmpPath / "source.json"
    Target = TmpPath / "target.f3d"
    Arguments = (
        "convert",
        str(Source),
        str(Target),
        "--from",
        "interchange.json",
        "--to",
        "fusion.f3d",
        "--overwrite",
        "--json",
    )
    _ = Source.write_text(BuildIntake().to_json(), encoding="utf-8")
    Result = CliProcess(TmpPath, *Arguments)
    assert Result.returncode == 0, Result.stderr
    assert LoadJson(Result.stdout)["dropped"] == []
    Prior = Target.read_bytes()
    Original = BuildIntake(PayloadRole.KBrep).to_json()
    _ = Source.write_text(Original, encoding="utf-8")
    Refusal = CliProcess(TmpPath, *Arguments)
    assert Refusal.returncode == 1 and Refusal.stdout == ""
    assert "RetainedPayload" in LoadJson(Refusal.stderr)["message"]
    assert Target.read_bytes() == Prior
    assert Source.read_text(encoding="utf-8") == Original
