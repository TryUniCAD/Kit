import json as JsonTools
import os as OsTools
from pathlib import Path
from typing import cast

from CanComment import CanComment
from Input.ReadOpening import ReadOpening
from ObjectMap import ObjectMap
from Security.ResolveChannel import ResolveChannel


# public requests must pass read only admission before protected jobs can start
def AdmitRun() -> None:
    EventName = OsTools.environ.get(
        "REVIEW_EVENT_NAME", OsTools.environ["GITHUB_EVENT_NAME"]
    )
    EventData = ObjectMap(
        JsonTools.loads(
            ResolveChannel(
                OsTools.environ.get(
                    "REVIEW_EVENT_PATH", OsTools.environ["GITHUB_EVENT_PATH"]
                )
            ).read_text()
        )
    )
    Config = ObjectMap(
        JsonTools.loads(
            Path(".agents/skills/standard-pr-practice/ReviewBot.json").read_text()
        )
    )
    IsAllowed = False
    if EventName == "workflow_dispatch":
        Reviewer = ObjectMap(cast(list[object], Config["Reviewers"])[0])
        IsAllowed = (
            Reviewer["Trigger"] == "opened+comment"
            and ReadOpening(OsTools.environ.get("GITHUB_REPOSITORY", ""), EventData)
            is not None
        )
    elif EventName == "issue_comment":
        IsAllowed = CanComment(
            OsTools.environ.get("GITHUB_REPOSITORY", ""),
            EventData,
            ObjectMap(Config["AccountReview"]),
        )
    with ResolveChannel(OsTools.environ["GITHUB_OUTPUT"]).open("a") as OutputFile:
        OutputFile.write(f"allowed={'true' if IsAllowed else 'false'}\n")


if __name__ == "__main__":
    AdmitRun()
