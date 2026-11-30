# isolated process environments must carry only the selected public slot metadata
import os as OsTools

# the production admission executable owns slot validation rather than an in-process substitute
import subprocess as ProcessTools

# regression calls must use the same interpreter as the complete suite
import sys as SysTools

# runner output channels must remain inside each isolated fixture workspace
import tempfile as TempTools

# production script identities are resolved independently of the fixture working directory
from pathlib import Path

# all capacity boundaries execute through the existing candidate suite
import pytest as Pytest


# the real admission process must select every independent stream and reject invalid capacity
@Pytest.mark.parametrize("Capacity", ("", "1", "2", "15", "0", "16", "invalid"))
def CheckSlotFlow(Capacity: str) -> None:
    RootPath = Path(__file__).resolve().parents[3]
    with TempTools.TemporaryDirectory() as TempName:
        WorkPath = Path(TempName)
        Outputs = []
        for RunNumber in range(1, 31):
            OutputPath = WorkPath / f"Output{RunNumber}"
            Result = ProcessTools.run(
                [
                    SysTools.executable,
                    str(RootPath / ".github/scripts/Review/SelectSlot.py"),
                ],
                cwd=WorkPath,
                env={
                    **OsTools.environ,
                    "GITHUB_OUTPUT": str(OutputPath),
                    "GITHUB_RUN_NUMBER": str(RunNumber),
                    "REVIEW_CAPACITY": Capacity,
                },
                capture_output=True,
                text=True,
                timeout=20,
                check=False,
            )
            if Capacity in ("0", "16", "invalid"):
                assert Result.returncode != 0
                assert not OutputPath.exists()
                continue
            assert Result.returncode == 0, Result.stderr
            Outputs.append(OutputPath.read_text())
        if Outputs:
            assert len(set(Outputs)) == int(Capacity or "1")
            assert Outputs[0] == "secret=CODEX_AUTH_JSON\ngroup=account-review-auth\n"
            if Capacity == "15":
                assert (
                    Outputs[14]
                    == "secret=CODEX_AUTH_JSON_15\ngroup=account-review-auth-15\n"
                )
