# SPDX-License-Identifier: MIT

from json import loads as DecodeJson
from pathlib import Path as FilePath
from subprocess import check_output as CommandOutput, run as RunProcess
from sys import executable as PythonExe

from tests.Research.SupervisorClient import KRepoRoot


# two-direction repair must leave the other native archive reads intact across reader processes
def CheckTypedReader(TmpPath: FilePath) -> None:
    Revision = CommandOutput(
        ["git", "rev-parse", "HEAD"], cwd=KRepoRoot, text=True, timeout=30
    ).strip()
    Script = (
        KRepoRoot
        / "re/automation/InferenceGrid/Authoring/Independent/CheckTypedReader.py"
    )
    OutputPath = TmpPath / "Reader"
    Result = RunProcess(
        [
            PythonExe,
            "-I",
            "-B",
            str(Script),
            "--reader-revision",
            Revision,
            "--output",
            str(OutputPath),
        ],
        cwd=TmpPath,
        capture_output=True,
        text=True,
        check=False,
        timeout=300,
    )
    assert Result.returncode == 0, Result.stderr
    Report = DecodeJson((OutputPath / "Receipt.json").read_bytes())
    assert Report["reader_revision"] == Revision
    assert Report["rule_promoted"] is False
    assert Report["native_acceptance"] == "not_established"
    assert len(Report["changed"]) == 1
    assert len(Report["unchanged"]) == 3
    assert set(Report["refused"]) == {"unknown", "join_count", "code_field", "schema"}
