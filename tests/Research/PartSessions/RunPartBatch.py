from subprocess import CompletedProcess, run as RunProcess
from sys import executable as PythonExec

from tests.Convert.Solidworks.PlainWriting.MeasurePlainDoc import KMeasureRoot


# a new interpreter exercises packet admission and evidence reads without borrowing a desktop
def RunPartBatch(*Arguments: str) -> CompletedProcess[str]:
    return RunProcess(
        (
            PythonExec,
            "-B",
            str(KMeasureRoot / "re/tooling/sw2026/RunPartRequests.py"),
            *Arguments,
        ),
        capture_output=True,
        encoding="utf-8",
        timeout=120,
        check=False,
    )
