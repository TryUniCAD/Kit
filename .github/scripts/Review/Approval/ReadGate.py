# draft and conflict state qualify code approval while ci remains an independent merge gate
def ReadGate(PullData: dict[str, object]) -> dict[str, object]:
    if PullData["draft"]:
        return {
            "passed": False,
            "reason": "The PR is a draft. Mark it ready for review.",
        }
    if PullData.get("mergeable") is False:
        return {
            "passed": False,
            "reason": "The PR has merge conflicts. Resolve them before requesting another review.",
        }
    if PullData.get("mergeable") is not True:
        return {
            "passed": False,
            "reason": "GitHub has not confirmed mergeability. Request another review once it does.",
        }
    return {
        "passed": True,
        "reason": "The PR is ready for review and has no merge conflicts.",
    }
