import json as JsonTools
import time as TimeTools
from pathlib import Path
from typing import cast

from ObjectMap import ObjectMap

from Runtime.ModelArguments import ModelArguments
from Runtime.RunAttempt import RunAttempt
from Runtime.ReadMissing import ReadMissing
from Runtime.ContinuePrompt import ContinuePrompt


# hosted failures need actionable categories without exposing account credentials or untrusted model output
def RunProcess(Runtime: dict[str, object], Prompt: str, Timeout: float) -> None:
    CurrentRuntime = {**Runtime}
    Deadline = TimeTools.monotonic() + Timeout
    Session = None
    ContextRetried = False
    Previous = None
    for Attempt in range(2):
        Current = ModelArguments(CurrentRuntime)
        ReportPath = Path(f"ReviewOutput/Report-{Attempt}.json")
        Current[Current.index("--output-last-message") + 1] = (
            f"/output/Report-{Attempt}.json"
        )
        Current[Current.index("--name") + 1] += f"-{Attempt}"
        if Session is not None:
            Current[-1:] = ["resume", Session, "-"]
        Session = RunAttempt(
            Current, Prompt, max(0.001, Deadline - TimeTools.monotonic()), Session
        )
        Report = JsonTools.loads(ReportPath.read_text())
        if type(Report.get("complete")) is not bool:
            raise ValueError("Invalid review completion state")
        Missing = ReadMissing(Runtime, Deadline)
        UsageData = ObjectMap(
            JsonTools.loads(Path("ReviewUsage/Usage.json").read_text())
        )
        UsageLast = ObjectMap(cast(list[object], UsageData["attempts"])[-1])
        CanContinue = UsageLast["usage_complete"] is True and (
            int(str(UsageData["base_api_equivalent_nano_usd"]))
            < int(str(Runtime.get("budget_cents", 25))) * 10000000
        )
        CurrentRuntime["budget_units"] = (
            int(str(Runtime.get("budget_cents", 25))) * 10000000
            - int(str(UsageData["base_api_equivalent_nano_usd"]))
        ) // 1000
        CanContinue = CanContinue and int(str(CurrentRuntime["budget_units"])) > 0
        if not CanContinue and (
            UsageLast["usage_complete"] is not True or Missing or not Report["complete"]
        ):
            UsageData["status"] = (
                "budget_exhausted"
                if UsageLast["usage_complete"] is True
                else "usage_unavailable"
            )
            Path("ReviewUsage/Usage.json").write_text(
                JsonTools.dumps(UsageData, indent=2) + "\n"
            )
            raise RuntimeError(
                "Review paused because its spending allowance or verified usage is unavailable"
            )
        if (
            Attempt == 1
            or not CanContinue
            or Missing == Previous
            or (not Missing and (Report["complete"] or ContextRetried))
        ):
            ReportPath.replace("ReviewOutput/Report.json")
            return
        Previous = Missing
        ContextRetried = not Missing
        Prompt = ContinuePrompt(Missing)
