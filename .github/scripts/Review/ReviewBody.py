import os as OsTools

from ObjectMap import ObjectMap
from Publication.FormatEvidence import FormatEvidence
from Publication.FormatFindings import FormatFindings
from Publication.ReviewSummary import ReviewSummary
from Publication.SafeText import SafeText


# every reported issue remains visible even when it cannot be attached to a changed diff line
def ReviewBody(
    Report: dict[str, object], Context: dict[str, object], Decision: dict[str, object]
) -> str:
    VerdictText, ReasonLabel = {
        "APPROVE": ("Approved", "Why approved"),
        "COMMENT": ("Not approved", "Why approval was withheld"),
        "REQUEST_CHANGES": ("Changes requested", "Why changes are required"),
    }[str(Decision["verdict"])]
    Coverage = (
        "complete" if Report["complete"] and Context["input_complete"] else "incomplete"
    )
    if Report["score"] is None:
        Coverage = "not assessed"
    elif "review_scope" in Context:
        Coverage = (
            "scoped diff assessment" if Report["complete"] else "partial assessment"
        )
    Sections = [
        f"## {VerdictText}",
        f"**{Decision['rating']}** · Coverage: **{Coverage}**",
        f"**{ReasonLabel}** — {' '.join(SafeText(Decision['reason']).split())}",
    ]
    Summary = ReviewSummary(Report["summary"])
    if Summary and Summary != Decision["reason"]:
        Sections.append(Summary)
    if (
        Report["score"] is None
        and Context.get("repository_name")
        and OsTools.environ.get("GITHUB_RUN_ID", "").isdecimal()
    ):
        Sections.append(
            f"[Workflow log](https://github.com/{Context['repository_name']}/actions/runs/{OsTools.environ['GITHUB_RUN_ID']})"
        )
    if "review_scope" in Context:
        Scope = ObjectMap(Context["review_scope"])
        Sections.append(
            f"Selected {Scope['selected_files']} of {Scope['changed_files']} changed files. "
            "Excerpts may be partial. Unselected code is outside this review."
        )
    if Report["findings"]:
        Sections.append(FormatFindings(Report, Context))
    Sections.append(FormatEvidence(Report, Context))
    if Context.get("mention_comment") is not None:
        Sections.append(f"Mention comment: {Context['mention_comment']}")
    Sections.append(f"Review snapshot: {ObjectMap(Context['evidence'])['review_id']}")
    Content = "\n\n".join(Sections)
    if len(Content) > 60000:
        raise ValueError("Review exceeds GitHub publication limit")
    return Content
