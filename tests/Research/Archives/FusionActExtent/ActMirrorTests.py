from hashlib import sha256 as DigestBytes
from json import loads as LoadJson
from pathlib import Path as FilePath
from subprocess import run as RunProcess
from sys import executable as PythonExe


# exercise pinned archives through the research process so record ownership cannot silently expand strict admission
def CheckActMirror(TmpPath: FilePath) -> None:
    Study = FilePath(__file__).resolve().parents[4] / "re/Fusion/ActMirror"
    Output = TmpPath / "Replay"
    Evidence = Study / "Evidence/Report.json"
    Result = RunProcess(
        [
            PythonExe,
            "-I",
            "-B",
            str(Study / "Replay.py"),
            "--output",
            str(Output),
            "--expect",
            str(Evidence),
        ],
        cwd=TmpPath,
        capture_output=True,
        timeout=300,
        check=False,
    )
    assert Result.returncode == 0, Result.stderr
    Report = (Output / "Report.json").read_bytes()
    assert Report == Evidence.read_bytes()
    Receipt = LoadJson((Output / "Receipt.json").read_bytes())
    assert Receipt["report_sha256"] == DigestBytes(Report).hexdigest()
    Summary = LoadJson(Report)
    assert Summary["totals"] == LoadJson(Result.stdout)
    assert len(Summary["boundaries"]) == len(Summary["owner_refusals"]) == 10
    assert Summary["totals"]["substitutions"] == {"BaseOccurrencePathValue": 19}
    assert Summary["residual_values_proven"] is Summary["native_acceptance"] is False
