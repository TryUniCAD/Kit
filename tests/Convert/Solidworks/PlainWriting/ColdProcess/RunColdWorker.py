from json import dumps as DumpJson, loads as LoadJson
from pathlib import Path as FilePath
from subprocess import run as RunProcess
from sys import executable as PythonExec
from typing import cast as CastValue

from convert.adapters.solidworks.Config.Rules.RootRules import PrefixRules
from convert.adapters.solidworks.Config.Rules.TailRules import AtomRules, MaterialRules
from tests.Convert.Solidworks.PlainWriting.MeasurePlainDoc import KMeasureRoot


# the first decode during guarded publication must work without inheriting any reader caches
def RunColdWorker(
    Folder: FilePath, Target: FilePath, Request: dict[str, object]
) -> dict[str, object]:
    Schema = KMeasureRoot / "src/convert/adapters/solidworks/Config/RootLayout.json"
    assert LoadJson(Schema.read_bytes()) == {
        "prefix": PrefixRules(),
        "material": MaterialRules(),
        "atoms": AtomRules(),
    }
    Worker = KMeasureRoot / "re/tooling/sw2026/CheckColdPartWrite.py"
    Outcome = RunProcess(
        (PythonExec, "-I", "-B", str(Worker), "--worker", str(Target.parent.resolve())),
        cwd=Folder,
        input=DumpJson(Request),
        capture_output=True,
        text=True,
        encoding="utf-8",
        check=False,
        timeout=90,
    )
    assert Outcome.returncode == 0, Outcome.stdout + Outcome.stderr
    assert not Outcome.stderr, Outcome.stderr
    return CastValue(dict[str, object], LoadJson(Outcome.stdout))
