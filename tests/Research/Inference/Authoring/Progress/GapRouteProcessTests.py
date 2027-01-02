# SPDX-License-Identifier: MIT

from json import loads as DecodeJson
from pathlib import Path as FilePath
from subprocess import check_output as CommandOutput, run as RunProcess
from sys import executable as PythonExe

from tests.Research.SupervisorClient import KRepoRoot


# a completed decision can still need captures and each retry must preserve its own training roster
def CheckGapRoutes(TmpPath: FilePath) -> None:
    Revision = CommandOutput(
        ["git", "rev-parse", "HEAD"], cwd=KRepoRoot, text=True, timeout=30
    ).strip()
    Script = (
        KRepoRoot
        / "re/automation/InferenceGrid/Authoring/Independent/CheckExperimentQueue.py"
    )
    Result = RunProcess(
        [
            PythonExe,
            "-I",
            "-B",
            str(Script),
            "--outstanding-only",
            "--registry-root",
            str(KRepoRoot),
            "--registry-revision",
            Revision,
            "--output",
            str(TmpPath / "PairedRoutes"),
        ],
        cwd=TmpPath,
        capture_output=True,
        text=True,
        check=False,
        timeout=240,
    )
    assert Result.returncode == 0, Result.stderr
    Report = DecodeJson(Result.stdout.splitlines()[-1])
    assert Report["registry_revision"] == Revision
    assert Report["captures"] == "synthetic"
    assert Report["native_acceptance"] == "not_established"
    assert set(Report["requests"]) == {"incomplete_controls", "missing_primitive"}
    assert len(set(Report["requests"].values())) == 2
