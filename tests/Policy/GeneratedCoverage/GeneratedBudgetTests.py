import hashlib as HashTools
import json as JsonTools
import subprocess as ProcessTools
from pathlib import Path
from typing import cast as CastValue

import pytest as Pytest

from tests.Policy.GeneratedCoverage.CreatePlan import CreatePlan
from tests.Policy.GeneratedCoverage.MakePlanRequest import MakePlanRequest
from tests.Policy.GeneratedCoverage.RunPlanContext import RunPlanContext
from tests.Policy.GeneratedCoverage.VerifyPlanInput import VerifyPlanInput
from tests.Policy.GeneratedCoverage.StripContextMut import StripContextMut


# generated reconstruction must reclaim patch space before any complete snapshot is irreversibly discarded
@Pytest.mark.parametrize("CaseName", ("budget", "oversize"))
def CheckPlanBudget(TmpPath: Path, CaseName: str) -> None:
    BeforeSha, HeadValue, EnvState = CreatePlan(TmpPath, CaseName)
    Request = MakePlanRequest(TmpPath, BeforeSha, HeadValue, EnvState)
    Baseline = RunPlanContext(TmpPath, Request, EnvState)
    Initial = JsonTools.loads(Baseline)
    assert len(Baseline.encode()) <= 900000
    VerifyPlanInput(Initial, CaseName, TmpPath, BeforeSha, EnvState)
    if CaseName == "oversize":
        return
    assert Initial["input_complete"] is True
    LinkSource = next(
        Source
        for Source in Initial["files"]
        if Source["path"] == "Documentation/Planning/Links.json"
    )
    assert 160000 < len(LinkSource["after"].encode()) <= 200000
    StripContextMut(Initial)
    PullData = CastValue(dict[str, object], Request["PullData"])
    Padding = 899000 - len(JsonTools.dumps(Initial).encode())
    assert Padding > 0
    assert len(Baseline.encode()) + Padding > 900000
    PullData["body"] = "b" * Padding
    Content = RunPlanContext(TmpPath, Request, EnvState)
    Context = JsonTools.loads(Content)
    assert len(Content.encode()) <= 900000
    assert Context["input_complete"] is True
    assert Context["body"] == PullData["body"]
    assert (
        next(
            Source
            for Source in Context["files"]
            if Source["path"] == "Documentation/Planning/Links.json"
        )["patch"]
        is None
    )
    assert any(
        Source.get("target_matches_before") is True for Source in Context["files"]
    )
    VerifyCount(Context, Initial)
    AssertReceipts(TmpPath, BeforeSha, HeadValue, EnvState, Context["files"])


# board and task receipts must survive the complete bounded reconstruction
def VerifyCount(Context: dict[str, object], Initial: dict[str, object]) -> None:
    Files = CastValue(list[dict[str, object]], Context["files"])
    assert not any("omitted" in Source for Source in Files)
    InitialFiles = CastValue(list[dict[str, object]], Initial["files"])
    Expected = {
        "Documentation/Planning/Generated/BoardData.js",
        "Documentation/Planning/Generated/BoardData.json",
        "Documentation/Planning/Generated/DependencyTiers.svg",
        "Documentation/Planning/Generated/Tasks.md",
    }
    assert {
        Source["path"] for Source in InitialFiles if "verified_generated" in Source
    } == Expected
    assert {
        Source["path"] for Source in Files if "verified_generated" in Source
    } == Expected


# exact board receipts remain required when the budget also reconstructs other generated views
def AssertReceipts(
    WorkPath: Path,
    BeforeSha: str,
    HeadValue: str,
    EnvState: dict[str, str],
    Files: list[dict[str, object]],
) -> None:
    Verified = {
        str(Source["path"]): CastValue(dict[str, object], Source["verified_generated"])
        for Source in Files
        if "verified_generated" in Source
    }
    assert {
        "Documentation/Planning/Generated/BoardData.js",
        "Documentation/Planning/Generated/BoardData.json",
        "Documentation/Planning/Generated/DependencyTiers.svg",
    } <= Verified.keys()
    for FileName, Receipts in Verified.items():
        for PhaseName, Revision in (("before", BeforeSha), ("after", HeadValue)):
            Content = ProcessTools.run(
                ["git", "show", f"{Revision}:{FileName}"],
                cwd=WorkPath,
                env=EnvState,
                capture_output=True,
                check=True,
            ).stdout
            assert Receipts[PhaseName] == {
                "bytes": len(Content),
                "sha256": HashTools.sha256(Content).hexdigest(),
            }


# oversized planning sources must fail closed even when generated outputs can otherwise be rebuilt
def CheckOversized(TmpPath: Path) -> None:
    BeforeSha, HeadValue, EnvState = CreatePlan(TmpPath, "oversized")
    Request = MakePlanRequest(TmpPath, BeforeSha, HeadValue, EnvState)
    Context = JsonTools.loads(RunPlanContext(TmpPath, Request, EnvState))
    LinkSource = next(
        Source
        for Source in Context["files"]
        if Source["path"] == "Documentation/Planning/Links.json"
    )
    assert Context["input_complete"] is False
    assert "omitted" in LinkSource
    assert not any("verified_generated" in Source for Source in Context["files"])
