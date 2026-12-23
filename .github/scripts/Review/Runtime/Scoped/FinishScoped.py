import json as JsonTools
from pathlib import Path

from ObjectMap import ObjectMap
from Runtime.Scoped.ReviewFailures import KReviewFailures
from Validate import ValidateReport


# completion preserves valid verdicts and findings without inventing approval after a transport failure
def FinishScoped(Context: dict[str, object], Reason: str) -> None:
    ReportPath = Path("ReviewOutput/Report.json")
    UsagePath = Path("ReviewUsage/Usage.json")
    Usage = ObjectMap(JsonTools.loads(UsagePath.read_text()))
    Report = None
    if ReportPath.exists():
        try:
            Report = ValidateReport(JsonTools.loads(ReportPath.read_text()), Context)
        except Exception:
            Reason = "invalid_report"
    elif Usage.get("status") == "budget_exhausted":
        Reason = "interrupted"
    if Report is None:
        Evidence = ObjectMap(Context["evidence"])
        Report = {
            "head": Evidence["head_sha"],
            "base": Evidence["base_sha"],
            "complete": True,
            "scope_matches": False,
            "score": None,
            "summary": KReviewFailures.get(Reason, KReviewFailures["failed"]),
            "findings": [],
        }
    ReportPath.write_text(JsonTools.dumps(Report))
    Usage["execution_status"] = Usage.get("status")
    Usage["status"] = "completed"
    Usage["completion_reason"] = Reason
    if not Usage.get("attempts"):
        Usage.update(
            usage_complete=True,
            reported_input_tokens=0,
            reported_cached_input_tokens=0,
            reported_output_tokens=0,
            base_api_equivalent_nano_usd=0,
            base_api_equivalent_usd="0.000000000",
            usage_source="no_model",
        )
    UsagePath.write_text(JsonTools.dumps(Usage, indent=2) + "\n")
