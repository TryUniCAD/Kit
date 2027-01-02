from json import loads as LoadJson
from pathlib import Path as FilePath

from tests.Convert.Commands.CliProcess import CliProcess
from tests.Convert.Runtime.RuntimeRules import KRootPath


# an occupied report path must keep its contents and direct operators to a safe retry
def TestDecodeRetry(TmpPath: FilePath) -> None:
    Source = KRootPath / "re/Fusion/WriterMeasurement/edited.f3d"
    Existing = TmpPath / "previous.json"
    _ = Existing.write_bytes(b"keep this report")
    Refused = CliProcess(TmpPath, "decode", str(Source), "-o", str(Existing))
    assert Refused.returncode == 1 and Refused.stdout == ""
    Error = LoadJson(Refused.stderr)
    assert Error["error"] == "FileExistsError"
    assert "unused path" in Error["message"] and "-o FILE" in Error["message"]
    assert Existing.name in Error["message"] and ".kit-" not in Error["message"]
    assert "--overwrite" not in Error["message"]
    assert Existing.read_bytes() == b"keep this report"
    Target = TmpPath / "inspection.json"
    Retry = CliProcess(TmpPath, "decode", str(Source), "-o", str(Target))
    assert Retry.returncode == 0 and Retry.stderr == ""
    Original = Target.read_bytes()
    Report = LoadJson(Original)
    assert Report["kind"] == "kit.decode" and Report["partial"] is False
    Conversion = CliProcess(TmpPath, "convert", str(Target), "Copy.json")
    assert Conversion.returncode == 1 and Conversion.stdout == ""
    Details = LoadJson(Conversion.stderr)
    assert Details["error"] == "TypeError"
    assert "kit decode report" in Details["message"]
    assert "Kit JSON model saved by kit convert" in Details["message"]
    assert (
        Existing.read_bytes() == b"keep this report" and Target.read_bytes() == Original
    )
    assert set(TmpPath.iterdir()) == {Existing, Target}
