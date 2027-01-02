import json as JsonTools
from pathlib import Path


# bounded fixture exits keep both revisions reviewable as the live task descriptions grow
def AlterLinksMut(TempPath: Path, CaseName: str) -> None:
    LinkPath = TempPath / "Documentation/Planning/Links.json"
    LinkData = JsonTools.loads(LinkPath.read_text())
    for EntryTask in LinkData["ExtraTasks"]:
        EntryTask["Exit"] = "Verify " + EntryTask["Id"]
    if CaseName != "baseline":
        TaskRow = LinkData["ExtraTasks"][0]
        TaskRow["Blocker"] = (
            TaskRow.get("Blocker", "") + " Coverage process boundary verification"
        )
    if CaseName == "oversize":
        LinkData["ExtraTasks"][0]["Exit"] += "x" * 160001
    if CaseName == "budget":
        LinkData["ExtraTasks"][0]["Exit"] += " Coverage process budget boundary" + (
            "&" * 15000 + "|" * 27000
        )
    if CaseName.startswith("view"):
        TaskData = LinkData["ExtraTasks"][0]
        TaskData["Status"] = "active" if TaskData["Status"] == "blocked" else "blocked"
    Content = JsonTools.dumps(LinkData, separators=(",", ":"))
    if CaseName in ("budget", "oversized"):
        Minimum = 170000 if CaseName == "budget" else 200001
        Content += " " * max(0, Minimum - len(Content.encode()))
    WriteCount = LinkPath.write_text(Content + "\n")
    assert WriteCount > 0
