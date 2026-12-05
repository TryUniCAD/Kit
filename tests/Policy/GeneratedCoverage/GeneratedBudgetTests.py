import json as JsonTools
from pathlib import Path
from typing import cast as CastValue

import pytest as Pytest

from tests.Policy.GeneratedCoverage.CreatePlan import CreatePlan
from tests.Policy.GeneratedCoverage.MakePlanRequest import MakePlanRequest
from tests.Policy.GeneratedCoverage.RunPlanContext import RunPlanContext


# generated reconstruction must reclaim patch space before any complete snapshot is irreversibly discarded
@Pytest.mark.parametrize("CaseName", ("budget", "oversize"))
def CheckPlanBudget(TmpPath: Path, CaseName: str) -> None:
    BeforeSha, HeadValue, EnvState = CreatePlan(TmpPath, CaseName)
    Request = MakePlanRequest(TmpPath, BeforeSha, HeadValue, EnvState)
    Baseline = RunPlanContext(TmpPath, Request, EnvState)
    Initial = JsonTools.loads(Baseline)
    if CaseName == "oversize":
        assert len(Baseline.encode()) <= 900000
        assert Initial["input_complete"] is False
        Source = next(
            Source
            for Source in Initial["files"]
            if Source["path"] == "Documentation/Planning/Links.json"
        )
        assert Source["omitted"] == (
            "Changed content requires a separate binary or large file review"
        )
        assert not any("verified_generated" in Source for Source in Initial["files"])
        return
    assert Initial["input_complete"] is True
    Source = next(
        Source
        for Source in Initial["files"]
        if Source["path"] == "Documentation/Planning/Links.json"
    )
    RootPath = Path(__file__).resolve().parents[3]
    assert JsonTools.loads(Source["before"]) == JsonTools.loads(
        (RootPath / "Documentation/Planning/Links.json").read_text()
    )
    Initial["related_context"]["sources"] = []
    for Source in Initial["files"]:
        if isinstance(Source.get("before"), str) and isinstance(
            Source.get("after"), str
        ):
            Source["patch"] = None
        if isinstance(Source.get("target"), str) and Source["target"] == Source.get(
            "before"
        ):
            Source["target"] = None
            Source["target_matches_before"] = True
    PullData = CastValue(dict[str, object], Request["PullData"])
    Padding = 870000 - len(JsonTools.dumps(Initial).encode())
    assert Padding > 0
    PullData["body"] = "b" * Padding
    Content = RunPlanContext(TmpPath, Request, EnvState)
    Context = JsonTools.loads(Content)
    assert len(Content.encode()) <= 900000
    assert Context["input_complete"] is True
    assert Context["body"] == PullData["body"]
    assert any(
        Source.get("target_matches_before") is True for Source in Context["files"]
    )
    assert not any("omitted" in Source for Source in Context["files"])
    assert (
        len([Source for Source in Context["files"] if "verified_generated" in Source])
        == 2
    )
