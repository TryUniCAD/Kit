from typing import cast

import pytest as Pytest

from tests.Policy.ReviewPublication.RunApproval import RunApproval


# the real publisher must separate ci from code approval while retaining every live approval boundary
@Pytest.mark.parametrize(
    "CaseName",
    (
        "pending",
        "opening",
        "moved",
        "failed",
        "draft",
        "conflict",
        "unknown",
        "stale",
        "late",
        "partial",
        "scope",
        "unsupported",
        "withdrawal",
        "scoped-five",
        "scoped-failed",
        "scoped-four",
        "scoped-blocking",
        "scoped-incomplete",
    ),
)
def CheckApproval(CaseName: str) -> None:
    Result, Requests = RunApproval(CaseName)
    Reviews = [
        cast(dict[str, object], Entry["payload"])
        for Entry in Requests
        if str(Entry["route"]).endswith("/reviews") and Entry["payload"] is not None
    ]
    assert not any("/collaborators/" in str(Entry["route"]) for Entry in Requests)
    if CaseName in ("stale", "moved"):
        assert Result.returncode != 0
        assert not Reviews
        return
    assert Result.returncode == 0, Result.stderr
    assert len(Reviews) == 1
    assert Reviews[0]["event"] == (
        "REQUEST_CHANGES"
        if CaseName in ("scoped-blocking", "withdrawal")
        else (
            "APPROVE"
            if CaseName in ("pending", "failed", "late", "scoped-five", "opening")
            else "COMMENT"
        )
    )
    Checks = [
        cast(dict[str, object], Entry["payload"])
        for Entry in Requests
        if str(Entry["route"]).endswith("/check-runs") and Entry["payload"] is not None
    ]
    assert len(Checks) == 1
    assert Checks[0]["conclusion"] == (
        "failure"
        if CaseName in ("scoped-blocking", "withdrawal")
        else (
            "success"
            if CaseName in ("pending", "failed", "late", "scoped-five", "opening")
            else "neutral"
        )
    )
    Message = str(Reviews[0]["body"])
    Output = cast(dict[str, str], Checks[0]["output"])
    VerifyMessage(CaseName, Message, Output)


# matching explanations and native receipts must survive both opening and mention publication
def VerifyMessage(CaseName: str, Message: str, Output: dict[str, str]) -> None:
    assert Output["summary"] == Message
    assert Output["title"] in Message
    assert Message.endswith("\n\nReview snapshot: review:process-fixture")
    if CaseName == "opening":
        assert "Mention comment:" not in Message
    else:
        assert Message.endswith(
            "\n\nMention comment: 123\n\nReview snapshot: review:process-fixture"
        )
    assert "budget" not in Message.lower()
    Reason = {
        "draft": "The PR is a draft",
        "conflict": "has merge conflicts",
        "unknown": "has not confirmed mergeability",
        "withdrawal": "could not confirm withdrawal",
        "partial": "did not finish assessing",
        "scope": "do not match the stated scope",
        "scoped-four": "lacked the full required change to Evidence.md",
        "scoped-blocking": "P2 — Introduced error",
        "scoped-incomplete": "did not finish assessing",
        "scoped-failed": "failed before returning an assessment",
        "unsupported": "below the 4/5 approval threshold",
    }.get(CaseName, "The reviewed changes have no blocking findings")
    assert Reason in Message.partition("<details>")[0]
    if CaseName in ("scoped-failed", "unsupported"):
        assert Output["title"] == "Unscored"
        assert "3/5" not in Message and "No findings reported" not in Message
    if CaseName == "scoped-failed":
        assert "Selected 16 of 1832 changed files" in Message
        assert "not assessed" in Message
