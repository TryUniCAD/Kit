from json import dumps as DumpJson
from pathlib import Path as FilePath

from tests.Convert.Commands.CliProcess import CliProcess
from tests.Convert.Solidworks.PlainWriting.MakeColdSource import MakeColdSource


# a repeated passing flag cannot supersede a failed observation in the supplied report
def TestProofGuard(TmpPath: FilePath) -> None:
    Source, Envelope, _, _ = MakeColdSource(TmpPath, "Step")
    Receipt = TmpPath / "Measurement.json"
    Target = TmpPath / "Model.json"
    Original = DumpJson(Envelope)
    Changed = Original.replace('"passed": true', '"passed": false, "passed": true', 1)
    assert Changed != Original
    _ = Receipt.write_text(Changed, encoding="utf-8")
    Outcome = CliProcess(
        TmpPath,
        "convert",
        str(Source),
        str(Target),
        "--native-measurement",
        str(Receipt),
        "--json",
    )
    assert (
        Outcome.returncode == 1 and "Repeated SOLIDWORKS JSON field" in Outcome.stderr
    )
    assert not Target.exists()
