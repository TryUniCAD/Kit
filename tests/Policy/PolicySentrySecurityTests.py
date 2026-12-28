from __future__ import annotations

import os as OsTools
import subprocess as Subprocess
import sys as System
from pathlib import Path as FilePath


# subprocess imports exercise the dependency without changing the runner environment
def RunPolicy(
    CodeText: str, Override: str | None = None
) -> Subprocess.CompletedProcess[str]:
    RootPath = FilePath(__file__).resolve().parents[2]
    EnvValues = dict(OsTools.environ)
    EnvValues["PYTHONPATH"] = str(RootPath / "modules" / "PolicySentry")
    _ = EnvValues.pop("CUSTOM_ACCESS_OVERRIDES_FILE", None)
    if Override is not None:
        EnvValues["CUSTOM_ACCESS_OVERRIDES_FILE"] = Override
    return Subprocess.run(
        [System.executable, "-c", CodeText],
        cwd=RootPath,
        env=EnvValues,
        capture_output=True,
        text=True,
        check=False,
    )


# the package relative override boundary must allow its data and refuse traversal
def CheckOverride() -> None:
    CodeText = 'from policy_sentry.shared.awsdocs import get_action_access_level_overrides_from_yml; assert get_action_access_level_overrides_from_yml("s3")'
    RunResult = RunPolicy(CodeText, "data/access-level-overrides.yml")
    assert RunResult.returncode == 0, RunResult.stderr
    RunResult = RunPolicy(CodeText, "../../outside.yml")
    assert RunResult.returncode != 0
    assert "must remain inside" in RunResult.stderr


# malicious log values and malformed yaml must remain visible without forged records
def CheckFailures(TmpPath: FilePath) -> None:
    InputPath = TmpPath / "Bad.yaml"
    _ = InputPath.write_text("value: [\\n", encoding="utf-8")
    CodeText = (
        "import logging; from policy_sentry.shared.iam_data import get_service_prefix_data; "
        + "logging.basicConfig(level=logging.INFO,format='%(message)s'); get_service_prefix_data("
        + repr("bad\nforged\r\x1b")
        + ")"
    )
    RunResult = RunPolicy(CodeText)
    assert RunResult.returncode == 0, RunResult.stderr
    assert len(RunResult.stderr.splitlines()) == 1
    assert (
        "\\n" in RunResult.stderr
        and "\\r" in RunResult.stderr
        and "\\x1b" in RunResult.stderr
    )
    CodeText = "from policy_sentry.util.file import read_yaml_file; import sys; read_yaml_file(sys.argv[1])"
    RootPath = FilePath(__file__).resolve().parents[2]
    EnvValues = dict(OsTools.environ)
    EnvValues["PYTHONPATH"] = str(RootPath / "modules" / "PolicySentry")
    RunResult = Subprocess.run(
        [System.executable, "-c", CodeText, str(InputPath)],
        cwd=RootPath,
        env=EnvValues,
        capture_output=True,
        text=True,
        check=False,
    )
    assert RunResult.returncode != 0
    assert "ParserError" in RunResult.stderr
