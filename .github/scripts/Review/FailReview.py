import json as JsonTools
import os as OsTools
from pathlib import Path
from typing import cast as CastValue

from ApiCall import ApiCall
from ObjectMap import ObjectMap
from Usage.PostBudget import PostBudget
from Input.SelectRequest import SelectRequest


# failed runtime jobs need a native result instead of leaving contributors waiting for an absent review
def FailReview() -> None:
    Config = ObjectMap(
        JsonTools.loads(
            Path(".agents/skills/standard-pr-practice/ReviewBot.json").read_text()
        )
    )
    Settings = ObjectMap(Config["AccountReview"])
    if not Path("ReviewInput/Context.json").exists():
        ReportLostInput(Config)
        return
    Context = ObjectMap(JsonTools.loads(Path("ReviewInput/Context.json").read_text()))
    Evidence = ObjectMap(Context["evidence"])
    UsagePath = Path("ReviewUsage/Usage.json")
    Status = (
        ObjectMap(JsonTools.loads(UsagePath.read_text())).get("status")
        if UsagePath.exists()
        else None
    )
    if OsTools.environ.get("REVIEW_IMAGE_STATUS") == "failure":
        Status = "image_failed"
    Reason = {
        "image_failed": "The reviewer could not prepare its runtime image. The assessment never started.",
        "model_not_started": "The workflow stopped before the assessment started.",
        "timeout": "The review timed out before it could finish.",
        "budget_exhausted": "The review stopped before the assessment was ready.",
    }.get(str(Status), "The review workflow failed before it could confirm a result.")
    Coverage = (
        " · Coverage: **not assessed**"
        if Status in ("image_failed", "model_not_started")
        else ""
    )
    Summary = (
        f"## Not approved\n\n**Unscored**{Coverage}\n\n"
        f"**Why approval was withheld** — {Reason} Check the workflow run and request another review.\n\n"
        f"[Workflow log](https://github.com/{OsTools.environ['GITHUB_REPOSITORY']}/actions/runs/{OsTools.environ['GITHUB_RUN_ID']})"
    )
    if Context.get("mention_comment") is not None:
        Summary += f"\n\nMention comment: {Context['mention_comment']}"
    Summary += f"\n\nReview snapshot: {Evidence['review_id']}"
    CheckData = ObjectMap(
        ApiCall(
            f"repos/{OsTools.environ['GITHUB_REPOSITORY']}/check-runs",
            {
                "name": Settings["CheckName"],
                "head_sha": Evidence["head_sha"],
                "external_id": str(Evidence["review_id"]),
                "status": "completed",
                "conclusion": "neutral" if Status == "budget_exhausted" else "failure",
                "output": {
                    "title": "Review incomplete",
                    "summary": Summary,
                },
            },
        )
    )
    if ObjectMap(CheckData["app"])["id"] != Settings["AppId"]:
        raise ValueError("Unexpected failure report identity")
    PostBudget(
        OsTools.environ["GITHUB_REPOSITORY"],
        int(str(Evidence["pull_number"])),
        Summary,
        int(str(ObjectMap(CastValue(list[object], Config["Reviewers"])[0])["UserId"])),
    )


# cancelled jobs can lose output metadata even after admitting a valid request
def ReportLostInput(Config: dict[str, object]) -> None:
    RepoName = OsTools.environ["GITHUB_REPOSITORY"]
    Request = SelectRequest(RepoName, ObjectMap(Config["AccountReview"]), True)
    if Request is None:
        return
    PostBudget(
        RepoName,
        int(str(ObjectMap(Request["issue"])["number"])),
        "## Not approved\n\n**Unscored**\n\n"
        "**Why approval was withheld** — The workflow could not recover the requested revision. Request a new review.\n\n"
        f"[Workflow log](https://github.com/{RepoName}/actions/runs/{OsTools.environ['GITHUB_RUN_ID']})"
        + (
            f"\n\nMention comment: {ObjectMap(Request['comment'])['id']}"
            if "comment" in Request
            else ""
        ),
        int(str(ObjectMap(CastValue(list[object], Config["Reviewers"])[0])["UserId"])),
    )


if __name__ == "__main__":
    FailReview()
