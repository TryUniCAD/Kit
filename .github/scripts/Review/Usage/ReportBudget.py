import json as JsonTools
import os as OsTools
from pathlib import Path
from typing import cast as CastValue

from ApiCall import ApiCall
from ObjectMap import ObjectMap
from Usage.PostBudget import PostBudget


# spending exhaustion is a visible paused review rather than an omitted source verdict or approval
def ReportBudget() -> None:
    Event = ObjectMap(JsonTools.loads(Path("ReviewRequest/Event.json").read_text()))
    PullNumber = int(str(ObjectMap(Event["issue"])["number"]))
    PullData = ObjectMap(
        ApiCall(f"repos/{OsTools.environ['GITHUB_REPOSITORY']}/pulls/{PullNumber}")
    )
    Config = ObjectMap(
        JsonTools.loads(
            Path(".agents/skills/standard-pr-practice/ReviewBot.json").read_text()
        )
    )
    Settings = ObjectMap(Config["AccountReview"])
    Summary = (
        "## Not approved\n\n**Unscored**\n\n"
        "**Why approval was withheld** — No review capacity was available. The review did not start. Request another review later.\n\n"
        f"[Workflow log](https://github.com/{OsTools.environ['GITHUB_REPOSITORY']}/actions/runs/{OsTools.environ['GITHUB_RUN_ID']})"
    )
    CheckData = ObjectMap(
        ApiCall(
            f"repos/{OsTools.environ['GITHUB_REPOSITORY']}/check-runs",
            {
                "name": Settings["CheckName"],
                "head_sha": ObjectMap(PullData["head"])["sha"],
                "external_id": f"budget:{OsTools.environ['GITHUB_RUN_ID']}",
                "status": "completed",
                "conclusion": "neutral",
                "output": {
                    "title": "Review could not start",
                    "summary": Summary,
                },
            },
        )
    )
    if ObjectMap(CheckData["app"])["id"] != Settings["AppId"]:
        raise ValueError("Unexpected budget report identity")
    PostBudget(
        OsTools.environ["GITHUB_REPOSITORY"],
        PullNumber,
        Summary,
        int(str(ObjectMap(CastValue(list[object], Config["Reviewers"])[0])["UserId"])),
    )


if __name__ == "__main__":
    ReportBudget()
