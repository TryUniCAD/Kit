from copy import deepcopy as DeepCopy
from json import loads as DecodeJson
from pathlib import Path as FilePath
from xml.etree.ElementTree import fromstring as ParseXml

from tests.Research.Planning.Progress.MakeSnapshot import MakeSnapshot
from tests.Research.Planning.Progress.MakeSnapshot import SnapshotData
from tests.Research.Planning.Progress.RunProgress import RunProgress


# distinct workflow states must not imply completion of the tracked feature
def MakeWorkflow() -> SnapshotData:
    Snapshot = MakeSnapshot()
    Snapshot["Items"].append(Snapshot["Items"][0])
    for Index, StatusName in enumerate(
        (
            "Planned",
            "Todo",
            "In Progress",
            "Blocked",
            "Verification",
            "In Review",
            "Tracking",
            "Needs Triage",
            "Cancelled",
            "Done",
        )
    ):
        ItemRow = DeepCopy(Snapshot["Items"][0])
        ItemRow["id"] = "workflow" + str(Index)
        for FieldRow in ItemRow["fieldValues"]["nodes"]:
            if FieldRow["field"]["name"] == "Scope ID":
                FieldRow["text"] = "sw:workflow:" + str(Index)
            if FieldRow["field"]["name"] == "Status":
                FieldRow["text"] = StatusName
        ItemRow["fieldValues"]["nodes"].append(
            {
                "field": {"name": "Recorded status"},
                "text": "implemented" if Index % 2 else "complete",
            }
        )
        if Index == 0:
            ItemRow["fieldValues"]["nodes"].append(
                {"field": {"name": "Feature progress"}, "text": "Not completed"}
            )
        Snapshot["Items"].append(ItemRow)
    return Snapshot


# rendered artifacts must agree with project state across both supported progress inventories
def CheckProgress(TmpPath: FilePath) -> None:
    Snapshot = MakeWorkflow()
    Process = RunProgress(TmpPath, Snapshot)
    assert Process.returncode == 0, Process.stderr
    OutputPath = TmpPath / "Output"
    ReportData = DecodeJson((OutputPath / "Progress.json").read_text(encoding="utf-8"))
    assert ReportData["Preview"] is True
    for FormatName in ("SOLIDWORKS", "Fusion"):
        States = [ItemRow["State"] for ItemRow in ReportData["Formats"][FormatName]]
        assert States[:4] == [
            "Not completed",
            "Complete",
            "Not completed",
            "Verified",
        ]
        assert all(State == "Not completed" for State in States[4:])
        ImagePath = OutputPath / (
            "Solidworks.svg" if FormatName == "SOLIDWORKS" else "Fusion.svg"
        )
        ImageText = ImagePath.read_text(encoding="utf-8")
        assert ParseXml(ImageText).tag.endswith("svg")
        assert "Complete · 1" in ImageText
        assert "Verified · 1" in ImageText
        assert "#6FE2FF" in ImageText
        assert "Preview snapshot" in ImageText
    FeatureText = (OutputPath / "Features.md").read_text(encoding="utf-8")
    assert "&lt;example&gt;" in FeatureText
    assert "### Complete (1)" in FeatureText
