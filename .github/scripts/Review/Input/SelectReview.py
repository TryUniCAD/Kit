from Input.ReadSnapshot import ReadSnapshot
from ObjectMap import ObjectMap


# the opening request cannot silently follow a changed head or a retargeted pull request
def SelectReview(
    RepoName: str, EventData: dict[str, object], Settings: dict[str, object]
) -> dict[str, object] | None:
    if "issue" not in EventData or not (
        "comment" in EventData or "opening" in EventData
    ):
        return None
    TargetPull = ObjectMap(EventData["issue"])["number"]
    if type(TargetPull) is not int or TargetPull < 1:
        raise ValueError("Invalid requested PR number")
    Evidence = ReadSnapshot(RepoName, TargetPull, Settings)
    if "opening" in EventData:
        Opening = ObjectMap(EventData["opening"])
        if any(
            Evidence[Field] != Opening[Field]
            for Field in ("head_sha", "head_repository_id", "base_ref", "repository_id")
        ):
            return None
        Evidence["opening"] = True
    return Evidence
