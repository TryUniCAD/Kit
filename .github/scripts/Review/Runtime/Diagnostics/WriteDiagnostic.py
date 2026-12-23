import json as JsonTools
from pathlib import Path

from Runtime.Diagnostics.ReadCoverage import ReadCoverage


# diagnostics explain execution boundaries without retaining model content or changing approval evidence
def WriteDiagnostic(Counts: dict[str, int], Outcome: str, Digest: str) -> None:
    OutputPath = Path("ReviewOutput")
    OutputPath.mkdir(exist_ok=True)
    HasReport = (OutputPath / "Report.json").is_file()
    Result = {
        "schema": 1,
        "process": Outcome,
        "events": Counts,
        "source_delivery": ReadCoverage(Digest),
        "report_available": HasReport,
        "assessment_available": HasReport and Outcome == "success",
    }
    (OutputPath / "Diagnostics.json").write_text(JsonTools.dumps(Result) + "\n")
