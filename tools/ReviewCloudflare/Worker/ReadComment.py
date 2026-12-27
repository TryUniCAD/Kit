from __future__ import annotations

from datetime import datetime
from time import time
from typing import TYPE_CHECKING
from urllib.parse import quote

from GithubCall import GithubCall
from ReadObject import ReadObject
from ReadRegistry import ReadRegistry

if TYPE_CHECKING:
    from WorkerTypes import ReviewSettings


# signed authors may request reassessment without granting outsiders access to other requests
async def ReadComment(
    Settings: ReviewSettings,
    Event: dict[str, object],
    Token: str,
    CommentId: int,
    PullNumber: int,
) -> float | None:
    Repository = Settings.REVIEW_REPOSITORY
    Registry = ReadRegistry(Settings)
    Comment = ReadObject(
        await GithubCall(Token, f"repos/{Repository}/issues/comments/{CommentId}")
    )
    CommentBody = Comment.get("body")
    CommentUser = ReadObject(Comment.get("user", {}))
    EventUser = ReadObject(ReadObject(Event.get("comment", {})).get("user", {}))
    CreatedText = Comment.get("created_at")
    if (
        not isinstance(CommentBody, str)
        or len(CommentBody) > 128
        or CommentBody.strip().lower()
        not in [
            Command.lower() for Command in Registry["AccountReview"]["MentionCommands"]
        ]
        or CommentUser.get("type") != "User"
        or CommentUser.get("id") != ReadObject(Event.get("sender", {})).get("id")
        or CommentUser.get("id") != EventUser.get("id")
        or Comment.get("issue_url")
        != f"https://api.github.com/repos/{Repository}/issues/{PullNumber}"
        or not isinstance(CreatedText, str)
        or CreatedText != Comment.get("updated_at")
    ):
        return None
    Created = datetime.fromisoformat(CreatedText.replace("Z", "+00:00")).timestamp()
    if not 0 <= time() - Created < 300:
        return None
    Login = CommentUser.get("login")
    if not isinstance(Login, str) or not 1 <= len(Login) <= 39:
        return None
    UserIdent = CommentUser.get("id")
    if type(UserIdent) is not int or UserIdent < 1:
        return None
    Author = ReadObject(ReadObject(Event["issue"]).get("user", {}))
    if Author.get("id") != UserIdent:
        Membership = await GithubCall(
            Token, f"repos/{Repository}/collaborators/{quote(Login, safe='')}"
        )
        if Membership is not None:
            return None
    return Created
