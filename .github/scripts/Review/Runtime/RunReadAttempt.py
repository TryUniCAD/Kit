import json as JsonTools
from pathlib import Path

from Runtime.ModelArguments import ModelArguments
from Runtime.RunAttempt import RunAttempt
from Runtime.Scoped.StoreReadReport import StoreReadReport


# failed adaptive attempts must retain validated findings without altering ordinary source mode failure behavior
def RunReadAttempt(
    Runtime: dict[str, object],
    Prompt: str,
    Timeout: float,
    Counts: dict[str, int],
    Session: str | None,
    Attempt: int,
) -> tuple[str, Path, bool]:
    Current = ModelArguments(Runtime)
    ReportPath = Path(f"ReviewOutput/Report-{Attempt}.json")
    Current[Current.index("--output-last-message") + 1] = (
        f"/output/Report-{Attempt}.json"
    )
    Current[Current.index("--name") + 1] += f"-{Attempt}"
    if Session is not None:
        Current[-1:] = ["resume", Session, "-"]
    try:
        Session = RunAttempt(Current, Prompt, Timeout, Session, Counts)
    finally:
        if Runtime.get("review_mode") == "adaptive-diff" and ReportPath.exists():
            StoreReadReport(ReportPath)
    Report = JsonTools.loads(ReportPath.read_text())
    IsComplete = Report.get("complete")
    if Runtime.get("review_mode") == "adaptive-diff":
        IsComplete = JsonTools.loads(Path("ReviewOutput/Report.json").read_text()).get(
            "complete"
        )
    if type(IsComplete) is not bool:
        raise ValueError("Invalid review completion state")
    return Session, ReportPath, IsComplete
