from json import loads as DecodeJson
from pathlib import Path as FilePath
from xml.etree.ElementTree import fromstring as ParseXml

from tests.Research.Planning.Progress.MakeSnapshot import MakeSnapshot
from tests.Research.Planning.Progress.RunProgress import RunProgress


# rendered artifacts must agree with project state across both supported progress inventories
def CheckProgress(TmpPath: FilePath) -> None:
    Snapshot = MakeSnapshot()
    Snapshot["Items"].append(Snapshot["Items"][0])
    Process = RunProgress(TmpPath, Snapshot)
    assert Process.returncode == 0, Process.stderr
    OutputPath = TmpPath / "Output"
    ReportData = DecodeJson((OutputPath / "Progress.json").read_text(encoding="utf-8"))
    assert ReportData["Preview"] is True
    for FormatName in ("SOLIDWORKS", "Fusion"):
        assert [ItemRow["State"] for ItemRow in ReportData["Formats"][FormatName]] == [
            "Not completed",
            "Complete",
            "Complete",
            "Verified",
        ]
        ImagePath = OutputPath / (
            "Solidworks.svg" if FormatName == "SOLIDWORKS" else "Fusion.svg"
        )
        ImageText = ImagePath.read_text(encoding="utf-8")
        assert ParseXml(ImageText).tag.endswith("svg")
        assert "Complete · 2 (50.0%)" in ImageText
        assert "Verified · 1 (25.0%)" in ImageText
        assert "#6FE2FF" in ImageText
        assert "Preview snapshot" in ImageText
    FeatureText = (OutputPath / "Features.md").read_text(encoding="utf-8")
    assert "&lt;example&gt;" in FeatureText
    assert "### Complete (2)" in FeatureText
