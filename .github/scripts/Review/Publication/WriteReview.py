from typing import cast

from ApiCall import ApiCall
from CheckPull import CheckPull
from ObjectMap import ObjectMap
from Publication.BuildReview import BuildReview
from Publication.WriteCheck import WriteCheck
from ReadPages import ReadPages
from Runtime.ReadDeadline import ReadDeadline


# native findings and ratings must remain publishable even when external conditions forbid approval
def WriteReview(
    RepoName: str,
    Context: dict[str, object],
    Report: dict[str, object],
    Reviewer: dict[str, object],
) -> None:
    Evidence = ObjectMap(Context["evidence"])
    PullRoute = f"repos/{RepoName}/pulls/{Evidence['pull_number']}"
    Publication = BuildReview(
        Context, Report, ReadPages(f"{PullRoute}/files") if Report["findings"] else []
    )
    Payload = ObjectMap(Publication["review"])
    if Payload["comments"]:
        Existing = ReadPages(f"{PullRoute}/comments")
        Posted = {
            (Entry.get("path"), Entry.get("line"), Entry.get("side"), Entry.get("body"))
            for Entry in Existing
            if ObjectMap(Entry["user"])["id"] == Reviewer["UserId"]
            and Entry.get("commit_id") == Report["head"]
        }
        Payload["comments"] = [
            Entry
            for Entry in cast(list[dict[str, object]], Payload["comments"])
            if (Entry["path"], Entry["line"], Entry["side"], Entry["body"])
            not in Posted
        ]
    CheckPull(RepoName, Evidence)
    ReadDeadline(Context)
    ReviewData = ObjectMap(ApiCall(f"{PullRoute}/reviews", Payload))
    if (
        ObjectMap(ReviewData["user"])["id"] != Reviewer["UserId"]
        or ReviewData["commit_id"] != Report["head"]
        or ReviewData["state"]
        != {
            "APPROVE": "APPROVED",
            "REQUEST_CHANGES": "CHANGES_REQUESTED",
            "COMMENT": "COMMENTED",
        }[str(Payload["event"])]
    ):
        raise ValueError("Unexpected review identity or revision")
    CheckPull(RepoName, Evidence)
    WriteCheck(RepoName, Context, Report, Reviewer, Publication)
