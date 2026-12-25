import json as JsonTools
from pathlib import Path

from ObjectMap import ObjectMap


# an unscored fallback can publish successfully even when the selected account cannot sign in
def CheckSlot() -> None:
    Evidence = ObjectMap(
        JsonTools.loads(Path("ReviewOutput/Diagnostics.json").read_text())
    )
    Usage = ObjectMap(JsonTools.loads(Path("ReviewUsage/Usage.json").read_text()))
    if Usage.get("completion_reason") == "authentication":
        raise SystemExit("The selected review slot could not sign in")
    if Evidence.get("assessment_available") is not True:
        raise SystemExit("The selected review slot returned no assessment")


if __name__ == "__main__":
    CheckSlot()
