from json import loads as LoadJson
from subprocess import run as RunProcess
from sys import executable as PythonExec
from typing import cast as CastValue
from zlib import ZLIB_RUNTIME_VERSION as DeflateRuntime

from pytest import mark as MarkTests

from tests.Convert.Solidworks.PlainWriting.MeasurePlainDoc import KMeasureRoot


# each family exercises both public routes with measured outputs and independently pinned pending files
@MarkTests.parametrize("UseClassic", (False, True))
@MarkTests.parametrize(
    ("Family", "Total", "Measured", "Edits"),
    (
        ("circle", 5, 2, 10),
        ("ellipse", 3, 2, 3),
        ("sized", 4, 2, 10),
        ("cut", 3, 1, 6),
        ("chamfer", 4, 2, 10),
        ("sweep", 4, 2, 12),
        ("shell", 5, 0, 10),
    ),
)
def TestFamilySdk(
    Family: str, Total: int, Measured: int, Edits: int, UseClassic: bool
) -> None:
    Outcome = RunProcess(
        (
            PythonExec,
            "-B",
            str(KMeasureRoot / "re/tooling/sw2026/CheckPartSdk.py"),
            Family,
            *(("--classic",) if UseClassic else ()),
        ),
        capture_output=True,
        encoding="utf-8",
        timeout=170,
        check=False,
    )
    assert Outcome.returncode == 0, Outcome.stdout + Outcome.stderr
    Report = CastValue(dict[str, object], LoadJson(Outcome.stdout))
    Cases = CastValue(list[dict[str, object]], Report["cases"])
    assert Report["family"] == Family and len(Cases) == Total
    assert sum(CastValue(int, Entry["edits"]) for Entry in Cases) == Edits
    assert Report["classic"] is UseClassic
    Alternate = not UseClassic and "zlib-ng" in DeflateRuntime
    assert [Entry["pending_compressor"] is None for Entry in Cases] == [
        Index < Measured and not Alternate for Index in range(Total)
    ]
    if Family == "circle":
        assert Report["same_metre"] == 15.626000000000001
    if Family == "sweep":
        assert Report["sweep_edit"] == (
            "refused"
            if Alternate
            else "e5c7565141dac97b7a7c331a9c7317a3a1bfdfc217915319ec91af18e4f8b9da"
        )
