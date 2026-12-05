import time as TimeTools

from Runtime.ResumeBudget import ResumeBudget
from Runtime.ReadMissing import ReadMissing
from Runtime.ContinuePrompt import ContinuePrompt
from Runtime.RunReadAttempt import RunReadAttempt


# unfinished source reads must resume within the same measured allowance and original execution deadline
def RunSourceTurns(
    Runtime: dict[str, object], Prompt: str, Timeout: float, Counts: dict[str, int]
) -> None:
    CurrentRuntime = {**Runtime}
    Deadline = TimeTools.monotonic() + Timeout
    Session = None
    ContextRetried = False
    Previous = None
    _ = ReadMissing(Runtime, Deadline)
    for Attempt in range(2):
        Session, ReportPath, IsComplete = RunReadAttempt(
            CurrentRuntime,
            Prompt,
            max(0.001, Deadline - TimeTools.monotonic()),
            Counts,
            Session,
            Attempt,
        )
        Missing = ReadMissing(Runtime, Deadline)
        if Runtime.get("review_mode") == "adaptive-diff" and IsComplete:
            Missing = []
        CurrentRuntime["budget_units"] = ResumeBudget(Runtime, Missing, IsComplete)
        CanContinue = int(str(CurrentRuntime["budget_units"])) > 0
        if (
            Attempt == 1
            or not CanContinue
            or Missing == Previous
            or (not Missing and (IsComplete or ContextRetried))
        ):
            if Runtime.get("review_mode") != "adaptive-diff":
                ReportPath.replace("ReviewOutput/Report.json")
            return
        Previous = Missing
        ContextRetried = not Missing
        Prompt = ContinuePrompt(Missing)
