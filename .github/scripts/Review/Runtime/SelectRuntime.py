import json as JsonTools
import os as OsTools
from pathlib import Path

from CheckPull import CheckPull
from HasMention import HasMention
from ObjectMap import ObjectMap
from ReadChecks import ReadChecks
from Security.ResolveChannel import ResolveChannel


# opening receipts are revision specific while a new mention explicitly requests reassessment
def SelectRuntime() -> None:
    Context = ObjectMap(JsonTools.loads(Path("ReviewInput/Context.json").read_text()))
    Evidence = ObjectMap(Context["evidence"])
    RepoName = OsTools.environ["GITHUB_REPOSITORY"]
    CheckPull(RepoName, Evidence)
    CommentId = Context.get("mention_comment")
    Config = ObjectMap(
        JsonTools.loads(
            Path(".agents/skills/standard-pr-practice/ReviewBot.json").read_text()
        )
    )
    Settings = ObjectMap(Config["AccountReview"])
    if Evidence.get("opening") is True and CommentId is None:
        ShouldRun = not any(
            ObjectMap(Check["app"])["id"] == Settings["AppId"]
            and Check["name"] == Settings["CheckName"]
            and Check.get("external_id") == Evidence["review_id"]
            for Check in ReadChecks(RepoName, str(Evidence["head_sha"]), Settings)
        )
    elif type(CommentId) is int and CommentId > 0 and "opening" not in Evidence:
        ShouldRun = not HasMention(
            RepoName, str(Evidence["head_sha"]), CommentId, Settings
        )
    else:
        raise ValueError("Account runtime requires one admitted opening or mention")
    with ResolveChannel(OsTools.environ["GITHUB_OUTPUT"]).open("a") as OutputFile:
        OutputFile.write(f"run={'true' if ShouldRun else 'false'}\n")


if __name__ == "__main__":
    SelectRuntime()
