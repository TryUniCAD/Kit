from json import loads as LoadJson
from pathlib import Path as FilePath
from subprocess import run as RunChild
from sys import executable as PythonPath, platform as HostPlatform

from pytest import mark as TestMark


# windows startup refusal must stop after the first owned process fails readiness
@TestMark.skipif(HostPlatform != "win32", reason="Windows startup process boundary")
def CheckStartupReceipt(TmpPath: FilePath) -> None:
    RootPath = FilePath(__file__).resolve().parents[4]
    Result = RunChild(
        [
            PythonPath,
            "-B",
            str(
                RootPath
                / "re/automation/Acceptance/SketchIdentity/LifecycleProcessSmoke.py"
            ),
            "--directory",
            str(TmpPath),
            "--startup-only",
        ],
        capture_output=True,
        text=True,
        timeout=120,
        check=False,
    )
    assert Result.returncode == 0, Result.stderr
    Evidence = LoadJson(Result.stdout)
    assert Evidence["status"] == "passed"
    assert Evidence["startup_process_cases"] == 1
    assert Evidence["real_native_launches"] == 0
