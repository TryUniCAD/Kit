from json import loads as LoadJson
from pathlib import Path as FilePath
from typing import cast as CastValue

from tests.Research.PartSessions.RetainPair import RetainPair
from tests.Research.PartSessions.RunPartBatch import RunPartBatch


# the reopened file must match both the saved bytes and the measurement before any new batch is trusted
def CheckSavedPair(TmpPath: FilePath) -> None:
    RetainPair(TmpPath)
    Options = (
        "inspect-edit",
        "--candidate",
        str(TmpPath / "Case02"),
        "--index",
        "0",
        "--source-sha256",
        "bb457171029fd821667fcc036088cda6ddc5590cb3ff8caef14ee1324a3f2aac",
        "--edit-sha256",
        "0a586ffa0954d8fbf01d820246e9f17957c35752beea8543fed547da72165846",
        "--reopen",
    )
    Target = TmpPath / "Case03"
    Matched = RunPartBatch(*Options, str(Target))
    assert Matched.returncode == 0, Matched.stderr
    Report = CastValue(dict[str, object], LoadJson(Matched.stdout))
    assert Report["comparison"] == "matched" and Report["build"] == "34.4.1"
    assert Report["parameter"] == "D1@Boss-Extrude1"
    assert "passed" not in Report
    Mismatch = RunPartBatch(*Options, str(TmpPath / "Case05"))
    assert Mismatch.returncode != 0 and "retained part differs" in Mismatch.stderr
    _ = (Target / "response.json").write_bytes(
        (TmpPath / "Case05/response.json").read_bytes()
    )
    Swapped = RunPartBatch(*Options, str(Target))
    assert Swapped.returncode != 0 and "measurement disagree" in Swapped.stderr
    _ = (TmpPath / "Case02/edit-0.SLDPRT").write_bytes(b"changed")
    Corrupt = RunPartBatch(*Options, str(Target))
    assert Corrupt.returncode != 0 and "saved edit digest differs" in Corrupt.stderr
