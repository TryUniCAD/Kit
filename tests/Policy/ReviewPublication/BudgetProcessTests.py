import json as JsonTools
import os as OsTools
import subprocess as ProcessTools
import sys as SysTools
import tempfile as TempTools
from pathlib import Path
from typing import cast

import pytest as Pytest

from tests.Policy.ReviewPublication.BudgetFixture import BudgetFixture


# a single daily ledger must charge reservations across all slots and reject invalid shared state
@Pytest.mark.parametrize(
    "CaseName", ("empty", "sharedfull", "reconciled", "invalid", "lastslot")
)
def CheckBudgetFlow(CaseName: str) -> None:
    RootPath = Path(__file__).resolve().parents[3]
    with TempTools.TemporaryDirectory() as TempName:
        WorkPath = Path(TempName)
        BudgetFixture(WorkPath, CaseName)
        ConfigPath = WorkPath / ".agents/skills/standard-pr-practice"
        ConfigPath.mkdir(parents=True)
        (ConfigPath / "ReviewBot.json").write_text(
            (
                RootPath / ".agents/skills/standard-pr-practice/ReviewBot.json"
            ).read_text()
        )
        Result = ProcessTools.run(
            [SysTools.executable, "-m", "Usage.ReserveBudget"],
            cwd=WorkPath,
            env={
                **OsTools.environ,
                "PATH": str(WorkPath) + OsTools.pathsep + OsTools.environ["PATH"],
                "PYTHONPATH": str(RootPath / ".github/scripts/Review"),
                "GITHUB_REPOSITORY": "TryUniCAD/Kit",
                "GITHUB_REF_NAME": "main",
                "GITHUB_RUN_ID": "9999",
                "GITHUB_RUN_ATTEMPT": "1",
                "GITHUB_OUTPUT": str(WorkPath / "Output"),
                "GITHUB_STEP_SUMMARY": str(WorkPath / "Summary"),
            },
            capture_output=True,
            text=True,
            check=False,
            timeout=120,
        )
        if CaseName == "invalid":
            assert Result.returncode != 0
            return
        assert Result.returncode == 0, Result.stderr
        Report = cast(
            dict[str, object],
            JsonTools.loads((WorkPath / "ReviewBudget/Budget.json").read_text()),
        )
    assert Report["allowed"] is (CaseName in ("empty", "reconciled", "lastslot"))
    assert Report["daily_budget_cents"] == 800
    assert Report["review_budget_cents"] == 25
    assert Report["observed_and_reserved_nano_usd"] == (
        0
        if CaseName == "empty"
        else (
            640000000
            if CaseName == "reconciled"
            else 7750000000 if CaseName == "lastslot" else 8000000000
        )
    )
