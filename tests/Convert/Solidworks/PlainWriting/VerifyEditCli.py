from pathlib import Path as FilePath

from tests.Convert.Commands.CliProcess import CliProcess


# the windows cli must resolve the measured native locator and reproduce the separately qualified stream
def VerifyEditCli(
    Source: FilePath, Receipt: FilePath, Destination: str, Expected: bytes
) -> None:
    Target = FilePath(Destination)
    Target.parent.mkdir()
    try:
        Outcome = CliProcess(
            Source.parent,
            "convert",
            str(Source),
            str(Target),
            "--native-measurement",
            str(Receipt),
            "--json",
        )
        assert Outcome.returncode == 0, Outcome.stdout + Outcome.stderr
        assert Target.read_bytes() == Expected
    finally:
        Target.unlink(missing_ok=True)
        Target.parent.rmdir()
