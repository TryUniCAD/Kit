from json import loads as LoadJson
from subprocess import run as RunProcess
from sys import executable as PythonExec
from typing import cast as CastValue

from pytest import mark as MarkTests

from tests.Convert.Solidworks.PlainWriting.MeasurePlainDoc import KMeasureRoot


# separate processes per family keep every complete json round trip inside the ordinary test limit
@MarkTests.parametrize(
    ("Family", "Natives"),
    (
        ("circle", (True, True, False, False, False)),
        ("ellipse", (True, True, False)),
        ("sized", (True, True, False, False)),
        ("cut", (True, False, False)),
        ("chamfer", (True, True, False, False)),
        ("sweep", (True, True, False, False)),
        ("shell", (False, False, False, False, False)),
    ),
)
def TestConversion(Family: str, Natives: tuple[bool, ...]) -> None:
    Outcome = RunProcess(
        (
            PythonExec,
            "-B",
            str(KMeasureRoot / "re/tooling/sw2026/CheckPartConversion.py"),
            Family,
        ),
        capture_output=True,
        encoding="utf-8",
        timeout=170,
        check=False,
    )
    assert Outcome.returncode == 0, Outcome.stdout + Outcome.stderr
    (Report,) = CastValue(dict[str, list[dict[str, object]]], LoadJson(Outcome.stdout))[
        "families"
    ]
    Cases = CastValue(list[dict[str, object]], Report["cases"])
    assert tuple(CaseValue["native"] == "measured" for CaseValue in Cases) == Natives
    assert all(
        CaseValue["json_only_archive_equal"] and CaseValue["edits"]
        for CaseValue in Cases
    )
    assert len(CastValue(dict[str, str], Report["refusals"])) >= 9
    assert ("measured_edit" in Report) == (Family == "sweep")
