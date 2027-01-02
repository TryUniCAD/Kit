from hashlib import sha256 as HashBytes
from json import dumps as DumpJson, loads as LoadJson
from pathlib import Path as FilePath
from typing import cast as CastValue

from pytest import mark as TestMark

from tests.Research.PartSessions.RunPartBatch import RunPartBatch
from tests.Research.PartSessions.SyntheticPair import KEditorStart, SyntheticPair


# the retained bytes must bind each separate process to the exact source and response
def CheckFreshPair(TmpPath: FilePath) -> None:
    Options = SyntheticPair(TmpPath)
    Matched = RunPartBatch(*Options)
    assert Matched.returncode == 0, Matched.stderr
    Report = CastValue(dict[str, object], LoadJson(Matched.stdout))
    assert Report["comparison"] == "matched"
    assert Report["parameter"] == "D1@Boss-Extrude1"
    assert "passed" not in Report
    for Stage, Folder in (("editor", "Case02"), ("reopen", "Case03")):
        Hashes = CastValue(dict[str, object], Report[Stage])
        for Record in ("request", "response"):
            Payload = (TmpPath / Folder / f"{Record}.json").read_bytes()
            assert Hashes[f"{Record}_sha256"] == HashBytes(Payload).hexdigest()


# a different pid alone cannot establish that the saved edit preceded the reopen
@TestMark.parametrize(
    "Started",
    (
        None,
        "windows:134449999999999999",
        KEditorStart,
        "windows:134450000000000001",
        "windows:134450000000000003",
        "windows:+134450000000000001",
        "windows:0134450000000000001",
    ),
)
def CheckReopenTime(TmpPath: FilePath, Started: str | None) -> None:
    Rejected = RunPartBatch(*SyntheticPair(TmpPath, Started))
    assert Rejected.returncode != 0 and "ValueError" in Rejected.stderr


# the editor and its own verifier require different process identifiers even with distinct lifetime records
def CheckPairPid(TmpPath: FilePath) -> None:
    Rejected = RunPartBatch(*SyntheticPair(TmpPath, ReusePid=True))
    assert Rejected.returncode != 0 and "fresh process" in Rejected.stderr


# neither an abnormal exit nor a partial diagnostic record can authorize a matching comparison
@TestMark.parametrize(
    ("Field", "Value"),
    (
        ("process_end", None),
        ("process_end", "windows:134450000000000003"),
        ("exit_code", 3221226356),
        ("exit_code", False),
        ("exit_observed", False),
        ("observations_truncated", True),
        ("secondary_failures", [{"stage": "shutdown"}]),
    ),
)
def CheckPairExit(TmpPath: FilePath, Field: str, Value: object) -> None:
    Options = SyntheticPair(TmpPath)
    Record = TmpPath / "Case02/response.json"
    Response = CastValue(dict[str, object], LoadJson(Record.read_bytes()))
    Response[Field] = Value
    _ = Record.write_text(DumpJson(Response), encoding="utf-8")
    Rejected = RunPartBatch(*Options)
    assert Rejected.returncode != 0 and "ValueError" in Rejected.stderr


# exact save return types matter independently in the worker response and its separate status record
@TestMark.parametrize("Filename", ("save-0.json", "response.json"))
@TestMark.parametrize("Status", ("[true, 0.0, 0]", "[true, 0, false]", "[1, 0, 0]"))
def CheckSaveTypes(TmpPath: FilePath, Filename: str, Status: str) -> None:
    Options = SyntheticPair(TmpPath)
    Record = TmpPath / "Case02" / Filename
    Before = Record.read_text(encoding="utf-8")
    Field = '"save_status": [true, 0, 0]'
    assert Before.count(Field) == 1
    _ = Record.write_text(
        Before.replace(Field, '"save_status": ' + Status), encoding="utf-8"
    )
    Rejected = RunPartBatch(*Options)
    assert Rejected.returncode != 0 and "ValueError" in Rejected.stderr


# a later clean return cannot supersede a conflicting save result in the same record
def CheckRepeatSave(TmpPath: FilePath) -> None:
    Options = SyntheticPair(TmpPath)
    Record = TmpPath / "Case02/save-0.json"
    Before = Record.read_text(encoding="utf-8")
    _ = Record.write_text(
        '{"save_status": [false, 1, 0], ' + Before[1:], encoding="utf-8"
    )
    Rejected = RunPartBatch(*Options)
    assert Rejected.returncode != 0 and "duplicate field" in Rejected.stderr
