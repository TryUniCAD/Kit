from json import dumps as DumpJson
from json import loads as LoadJson
from pathlib import Path as FilePath
from subprocess import run as RunProcess
from sys import executable as PythonExec


# saved failure intake must reject stale authorization before any model or native process can start
def TestStaleCorrectionPlan(TmpPath: FilePath) -> None:
    RootPath = FilePath(__file__).resolve().parents[3]
    ResultPath = TmpPath / "Failure.json"
    PlanPath = TmpPath / "Plan.json"
    ResultPath.write_text(DumpJson({"status": "failed"}), encoding="utf-8")
    PlanPath.write_text(
        DumpJson({"schema": 1, "base": "0" * 40, "repairs": []}), encoding="utf-8"
    )
    Outcome = RunProcess(
        [
            PythonExec,
            "-I",
            "-B",
            str(RootPath / "re/automation/EncoderRoundTrip/CodecCorrection.py"),
            "--result",
            str(ResultPath),
            "--plan",
            str(PlanPath),
            "--output",
            str(TmpPath / "Correction"),
        ],
        capture_output=True,
        text=True,
        timeout=30,
        check=False,
    )
    assert Outcome.returncode != 0
    assert "approved source revision" in Outcome.stderr
    assert not (TmpPath / "Correction").exists()


# successful round trips must never consume correction authorization or spend a model request
def TestSuccessfulCorrectionIntake(TmpPath: FilePath) -> None:
    RootPath = FilePath(__file__).resolve().parents[3]
    ResultPath = TmpPath / "Success.json"
    ResultPath.write_text(DumpJson({"status": "passed"}), encoding="utf-8")
    Outcome = RunProcess(
        [
            PythonExec,
            "-I",
            "-B",
            str(RootPath / "re/automation/EncoderRoundTrip/CodecCorrection.py"),
            "--result",
            str(ResultPath),
            "--plan",
            str(TmpPath / "AbsentPlan.json"),
            "--output",
            str(TmpPath / "Correction"),
        ],
        capture_output=True,
        text=True,
        timeout=30,
        check=False,
    )
    assert Outcome.returncode == 0, Outcome.stdout + Outcome.stderr
    assert LoadJson(Outcome.stdout) == {"status": "not_needed"}
    assert not (TmpPath / "Correction").exists()
