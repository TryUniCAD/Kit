import re as RegexTools
from subprocess import CalledProcessError

from ApiCall import ApiCall
from IsMention import IsMention
from ObjectMap import ObjectMap


# authors can request their own review and unrelated public commenters cannot spend the shared allowance
def CanComment(
    RepoName: str, EventData: dict[str, object], Settings: dict[str, object]
) -> bool:
    if not IsMention(EventData, Settings):
        return False
    Commenter = ObjectMap(ObjectMap(EventData["comment"])["user"])
    LoginName = str(Commenter["login"])
    if not RegexTools.fullmatch(r"[A-Za-z0-9-]{1,39}", LoginName):
        raise ValueError("Invalid commenter identity")
    UserIdent = Commenter["id"]
    if (
        type(UserIdent) is not int
        or UserIdent < 1
        or ObjectMap(EventData["sender"])["id"] != UserIdent
    ):
        raise ValueError("Comment sender identity mismatch")
    if ObjectMap(ObjectMap(EventData["issue"])["user"])["id"] == UserIdent:
        return True
    try:
        return ApiCall(f"repos/{RepoName}/collaborators/{LoginName}") is None
    except CalledProcessError as Error:
        if "HTTP 404" in str(Error.stderr):
            return False
        raise
