import json as JsonTools
import os as OsTools
import re as RegexTools

from ApiCall import ApiCall
from ObjectMap import ObjectMap


# only the original opening can select a revision without a comment
def ReadOpening(
    RepoName: str, EventData: dict[str, object]
) -> dict[str, object] | None:
    Inputs = ObjectMap(EventData.get("inputs", {}))
    Payload = Inputs.get("opening")
    if (
        OsTools.environ["GITHUB_EVENT_NAME"] != "workflow_dispatch"
        or OsTools.environ.get("GITHUB_ACTOR_ID") != "41898282"
        or OsTools.environ.get("GITHUB_RUN_ATTEMPT") != "1"
        or Inputs.get("comment")
        or not isinstance(Payload, str)
        or not 1 <= len(Payload) <= 4096
    ):
        return None
    try:
        Opened = ObjectMap(JsonTools.loads(Payload))
    except ValueError:
        return None
    for Identity in ("id", "repository_id", "head_repository_id"):
        Number = Opened.get(Identity)
        if type(Number) is not int or Number < 1:
            return None
    Repository = ObjectMap(EventData.get("repository", {}))
    PullNumber = Opened.get("number")
    if (
        type(PullNumber) is not int
        or PullNumber < 1
        or Repository.get("full_name") != RepoName
        or Opened.get("repository_id") != Repository["id"]
        or not RegexTools.fullmatch("[0-9a-f]{40}", str(Opened.get("head_sha")))
        or OsTools.environ.get("GITHUB_REF")
        != f"refs/heads/{Repository['default_branch']}"
    ):
        return None
    Current = ObjectMap(ApiCall(f"repos/{RepoName}/pulls/{PullNumber}"))
    HeadData = ObjectMap(Current["head"])
    BaseData = ObjectMap(Current["base"])
    if (
        Current["state"] != "open"
        or Current["number"] != PullNumber
        or Current["id"] != Opened["id"]
        or not HeadData.get("repo")
        or ObjectMap(HeadData["repo"])["id"] != Opened["head_repository_id"]
        or HeadData["sha"] != Opened["head_sha"]
        or ObjectMap(BaseData["repo"])["id"] != Repository["id"]
        or BaseData["ref"] != Opened.get("base_ref")
    ):
        return None
    return {
        "issue": {"number": PullNumber},
        "opening": {
            "created_at": Current["created_at"],
            "head_sha": HeadData["sha"],
            "head_repository_id": ObjectMap(HeadData["repo"])["id"],
            "base_ref": BaseData["ref"],
            "repository_id": Repository["id"],
        },
    }
