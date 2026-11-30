import json as JsonTools
import os as OsTools
from pathlib import Path

from ObjectMap import ObjectMap


# stopping at the target leaves measured response headroom below the reserved review limit
def StopAllowance() -> int:
    Settings = ObjectMap(
        ObjectMap(
            JsonTools.loads(
                Path(".agents/skills/standard-pr-practice/ReviewBot.json").read_text()
            )
        )["AccountReview"]
    )
    TargetCents = int(str(Settings["ReviewTargetCents"]))
    LimitCents = int(OsTools.environ.get("REVIEW_BUDGET_CENTS", "25"))
    if not 1 <= TargetCents <= LimitCents <= 30:
        raise ValueError("Invalid review stopping allowance")
    return TargetCents
