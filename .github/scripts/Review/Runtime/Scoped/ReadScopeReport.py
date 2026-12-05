import json as JsonTools
from pathlib import Path

from ObjectMap import ObjectMap

from Validate import ValidateReport
from Bundle.CheckCoverage import CheckCoverage


# interrupted or incomplete source assessments must preserve validated findings while refusing a fabricated complete verdict
def ReadScopeReport(
    Context: dict[str, object], Reason: str
) -> dict[str, object] | None:
    Report = None
    ReportPath = Path("ReviewOutput/Report.json")
    if ReportPath.exists():
        try:
            Candidate = ObjectMap(JsonTools.loads(ReportPath.read_text()))
            if type(Candidate.get("complete")) is not bool:
                raise ValueError("Invalid review completion state")
            Report = ValidateReport({**Candidate, "complete": False}, Context)
            if Candidate["complete"] and Reason == "model_returned":
                try:
                    CheckCoverage(Context)
                except Exception:
                    Report["scope_matches"] = False
                    Report["summary"] = (
                        "Incomplete immutable source coverage; "
                        + str(Report["summary"])[:5000]
                    )
                else:
                    Report["complete"] = True
        except Exception:
            Report = None
    return Report
