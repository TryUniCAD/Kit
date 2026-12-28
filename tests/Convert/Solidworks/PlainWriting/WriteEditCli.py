from json import loads as LoadJson
from pathlib import Path as FilePath

from tests.Convert.Commands.CliProcess import CliProcess


# both native publications must report their exact offline acceptance and match the independently verified bytes
def WriteEditCli(
    Source: FilePath, Target: FilePath, Receipt: FilePath, Expected: bytes
) -> None:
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
    Report = LoadJson(Outcome.stdout)
    assert Report["source_format"] == "interchange.json"
    assert Report["destination_format"] == "solidworks.sldprt"
    assert Report["application_usable"] is Report["vendor_loadable"] is True
    assert Report["dropped"] == []
    assert Report["acceptance"] == (
        "Exact output matches the caller supplied offline SOLIDWORKS native measurement"
    )
    assert Report["bytes_written"] == len(Expected)
    assert Target.read_bytes() == Expected
