from typing import cast

from Approval.ExplainInputs import ExplainInputs
from ObjectMap import ObjectMap


# minor suggestions should remain visible without blocking an otherwise qualified approval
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
    GateInfo = ObjectMap(Context["approval_gate"])
    Rating = f"Soundness: {Score}/5" if Score is not None else "Unscored"
    IsEligible = False
    Verdict = "COMMENT"
    if Blocking is not None:
        Verdict = "REQUEST_CHANGES"
        Reason = f"{Blocking['priority']} — {str(Blocking['title']).strip()[:180]}"
    elif Score is None:
        Reason = str(Report["summary"])
    elif not Report["complete"]:
        Rating = "Unscored"
        Reason = (
            "The reviewer did not finish assessing the changes. Request another review."
        )
    elif Score < Minimum:
        Rating = "Unscored"
        Reason = f"The assessment fell below the {Minimum}/5 approval threshold without identifying a blocking defect. Request a fresh review."
    elif not Scoped and not Context["input_complete"]:
        Reason = ExplainInputs(Context)
    elif not Scoped and not Report["scope_matches"]:
        Reason = "The changes do not match the stated scope. Update the changes or the PR description."
    else:
        IsEligible = True
        if GateInfo["passed"]:
            Verdict = "APPROVE"
            Reason = (
                "Only advisory suggestions remain."
                if Findings
                else "The reviewed changes have no blocking findings."
            )
        else:
            Reason = str(GateInfo["reason"])
    return {
        "eligible": IsEligible,
        "verdict": Verdict,
        "reason": Reason,
        "rating": Rating,
    }
