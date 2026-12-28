from json import dumps as DumpJson
from pathlib import Path as FilePath

from tests.Convert.Commands.CliProcess import CliProcess
from tests.Convert.Solidworks.PlainWriting.MakeColdSource import MakeColdSource


# a changed save event must never authorize the source projection or replace an existing interchange document
def TestStaleExport(TmpPath: FilePath) -> None:
    Source, Envelope, _, _ = MakeColdSource(TmpPath, "Step")
    Receipt = TmpPath / "Stale.json"
    _ = Receipt.write_text(DumpJson({**Envelope, "written_at": 1}), encoding="utf-8")
    Target = TmpPath / "Original.json"
    _ = Target.write_bytes(b"untouched")
    Outcome = CliProcess(
        TmpPath,
        "convert",
        str(Source),
        str(Target),
        "--overwrite",
        "--native-measurement",
        str(Receipt),
        "--json",
    )
    assert Outcome.returncode == 1 and "Traceback" not in Outcome.stderr
    assert Target.read_bytes() == b"untouched"
