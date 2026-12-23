from typing import cast

from Approval.ExplainInputs import ExplainInputs
from ObjectMap import ObjectMap


# the same decision binds every published reason and rating to the actual native verdict
def ReadDecision(
    Report: dict[str, object], Context: dict[str, object]
) -> dict[str, object]:
    Settings = ObjectMap(Context["settings"])
    Priorities = cast(list[object], Settings["BlockingPriorities"])
    if Priorities != ["P1", "P2"]:
        raise ValueError("Unexpected blocking priority policy")
    Findings = [ObjectMap(Entry) for Entry in cast(list[object], Report["findings"])]
    Blocking = next(
        (
            Entry
            for Priority in Priorities
            for Entry in Findings
            if Entry["priority"] == Priority
        ),
        None,
    )
    Score = cast(int | None, Report["score"])
    Minimum = int(str(Settings["MinimumScore"]))
    Scoped = (
        ObjectMap(Context["review_runtime"]).get("review_mode") == "adaptive-diff"
        and Score == 5
    )
    Neutral = {"eligible": False, "verdict": "COMMENT", "rating": "Unscored"}
    Rating = f"Soundness: {Score}/5"
    if Blocking is not None:
        return {
            "eligible": False,
            "verdict": "REQUEST_CHANGES",
            "rating": Rating,
            "reason": f"{Blocking['priority']} — {str(Blocking['title']).strip()[:180]}",
        }
    if Score is None:
        return {**Neutral, "reason": Report["summary"]}
    if not Report["complete"]:
        return {
            **Neutral,
            "reason": "The reviewer did not finish assessing the changes. Request another review.",
        }
    if Score < Minimum:
        return {
            **Neutral,
            "reason": f"The assessment fell below the {Minimum}/5 approval threshold without identifying a blocking defect. Request a fresh review.",
        }
    if not Scoped and not Context["input_complete"]:
        return {**Neutral, "rating": Rating, "reason": ExplainInputs(Context)}
    if not Scoped and not Report["scope_matches"]:
        return {
            **Neutral,
            "rating": Rating,
            "reason": "The changes do not match the stated scope. Update the changes or the PR description.",
        }
    GateInfo = ObjectMap(Context["approval_gate"])
    if not GateInfo["passed"]:
        return {
            **Neutral,
            "eligible": True,
            "rating": Rating,
            "reason": GateInfo["reason"],
        }
    return {
        "eligible": True,
        "verdict": "APPROVE",
        "rating": Rating,
        "reason": (
            "Only advisory suggestions remain."
            if Findings
            else "The reviewed changes have no blocking findings."
        ),
    }
