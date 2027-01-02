import json as JsonTools
import os as OsTools

from ApiCall import ApiCall
from Input.ReadOpening import ReadOpening
from IsCommand import IsCommand
from ObjectMap import ObjectMap
from ReadMention import ReadMention
from Security.ResolveChannel import ResolveChannel


# only native openings and independently verified comments can request the protected runtime
def SelectRequest(
    RepoName: str, Settings: dict[str, object], QueueMode: bool = False
) -> dict[str, object] | None:
    EventName = OsTools.environ["GITHUB_EVENT_NAME"]
    EventData = ObjectMap(
        JsonTools.loads(
            ResolveChannel(OsTools.environ["GITHUB_EVENT_PATH"]).read_text()
        )
    )
    Inputs = ObjectMap(EventData.get("inputs", {}))
    if Inputs.get("opening"):
        return ReadOpening(RepoName, EventData)
    CommentId = Inputs.get("comment") if EventName == "workflow_dispatch" else None
    if not CommentId:
        return None
    if not str(CommentId).isdigit() or int(str(CommentId)) < 1:
        raise ValueError("Invalid requested comment identity")
    Comment = ObjectMap(ApiCall(f"repos/{RepoName}/issues/comments/{CommentId}"))
    if (
        str(Comment.get("id")) == str(CommentId)
        and IsCommand(Comment.get("body"), Settings)
        and Comment["created_at"] == Comment["updated_at"]
        and ObjectMap(Comment["user"]).get("type") == "User"
    ):
        Request = ReadMention(RepoName, Comment, Settings, QueueMode)
        if Request is not None:
            return Request
    raise ValueError("Requested comment is unauthorized invalid or already handled")
