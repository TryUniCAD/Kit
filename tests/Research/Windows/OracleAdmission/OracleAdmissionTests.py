# SPDX-License-Identifier: MIT
from pathlib import Path as FilePath
from subprocess import run as RunProcess
from sys import executable as PythonBinary, platform as PlatformName

import pytest as Pytest

# the fixed driver exercises windows mutex ownership without launching a cad application
KProbePath = (
    FilePath(__file__).resolve().parents[4]
    / "re/automation/CaptureTools/Catalogue/SolidWorks/OracleAdmissionChecks.py"
)


# process boundary admission must preserve cancellation and immutable input ownership
@Pytest.mark.skipif(PlatformName != "win32", reason="Windows desktop mutex boundary")
@Pytest.mark.parametrize(
    "Scenario",
    [
        "wait",
        "cancel",
        "alter",
        "expire",
        "legacy",
        "host",
        "manifest",
        "pool",
        "deadline",
        "input",
        "job",
    ],
)
def CheckOracleWait(TmpPath: FilePath, Scenario: str) -> None:
    Outcome = RunProcess(
        [PythonBinary, "-B", str(KProbePath), Scenario],
        cwd=TmpPath,
        capture_output=True,
        text=True,
        timeout=45,
        check=False,
    )
    assert Outcome.returncode == 0, Outcome.stdout + Outcome.stderr
