from hashlib import sha256 as CalcSha
from json import loads as LoadJson
from pathlib import Path as FilePath

from convert.api.ApiOpen import OpenDocument
from tests.Convert.Commands.CliProcess import CliProcess


# reimport must carry the edited identity after the second native source disappears
def ReadEditCli(
    Source: FilePath, Target: FilePath, Receipt: FilePath, Expected: bytes
) -> None:
    Outcome = CliProcess(
        Target.parent,
        "convert",
        str(Source),
        str(Target),
        "--native-measurement",
        str(Receipt),
        "--json",
    )
    assert Outcome.returncode == 0, Outcome.stdout + Outcome.stderr
    Report = LoadJson(Outcome.stdout)
    assert Report["source_format"] == "solidworks.sldprt"
    assert Report["destination_format"] == "interchange.json"
    assert Report["dropped"] == []
    Source.unlink()
    Model = OpenDocument(Target, StrictMode=True)
    assert Model.source.sha256 == CalcSha(Expected).hexdigest()
    assert Model.metadata["solidworks.part_locator"] == str(Source)
    assert (
        Model.metadata["solidworks.part_epoch"]
        == LoadJson(Receipt.read_bytes())["written_at"]
    )
    assert Model.brep is None and not Model.brep_payloads
    TextValue = Target.read_text(encoding="utf-8")
    assert "solidworks_source_bytes" not in TextValue and "$bytes" not in TextValue
