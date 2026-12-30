from json import loads as LoadJson
from subprocess import run as RunProcess
from sys import executable as PythonExec
from typing import cast as CastValue

from tests.Convert.Solidworks.PlainWriting.MeasurePlainDoc import KMeasureRoot


# a fresh process keeps the real writer reader sweep links and receipt gate inside one boundary
def TestSweepWriter() -> None:
    Outcome = RunProcess(
        (
            PythonExec,
            "-B",
            str(KMeasureRoot / "re/tooling/sw2026/CheckSweepWriter.py"),
        ),
        capture_output=True,
        encoding="utf-8",
        timeout=90,
        check=False,
    )
    assert Outcome.returncode == 0, Outcome.stdout + Outcome.stderr
    Report = CastValue(dict[str, object], LoadJson(Outcome.stdout))
    Cases = CastValue(list[dict[str, object]], Report["cases"])
    assert [CaseValue["native"] == "pending" for CaseValue in Cases] == [
        False,
        False,
        True,
        True,
    ]
    assert len(CastValue(dict[str, str], Report["refusals"])) == 20
