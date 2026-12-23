import json as JsonTools
from pathlib import Path

from ObjectMap import ObjectMap
from Runtime.Scoped.ReviewFailures import KReviewFailures
from Validate import ValidateReport


# completion preserves valid verdicts and findings without inventing approval after a transport failure
def FinishScoped(
    Context: dict[str, object], Reason: str, Category: str | None = None
) -> str:
    ReportPath = Path("ReviewOutput/Report.json")
    UsagePath = Path("ReviewUsage/Usage.json")
    Usage = ObjectMap(JsonTools.loads(UsagePath.read_text()))
    Report = None
    if ReportPath.is_file() and ReportPath.stat().st_size:
        try:
            Validated = ValidateReport(JsonTools.loads(ReportPath.read_text()), Context)
            if Validated["score"] is None:
                raise ValueError("Only the host can issue an unscored report")
            Report = Validated
        except Exception:
            Reason = "invalid_report"
    elif Usage.get("status") == "budget_exhausted":
        Reason = "interrupted"
    Outcome = "success"
    if Report is None:
        Outcome = "timeout" if Reason == "timeout" else "failure"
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
    if Category is not None:
        Usage["failure_category"] = (
            Category
            if Category
            in (
                "budget_exhausted",
                "refresh_rotated",
                "refresh_failed",
                "authentication",
                "model_unavailable",
                "unsupported_capability",
                "feature_rejected",
                "command_rejected",
                "permission_denied",
                "sandbox_failed",
                "container_denied",
                "certificate_authority",
                "certificate_failed",
                "connection_failed",
                "rate_limited",
                "quota_reached",
                "timeout",
                "invalid_request",
                "server",
                "unknown",
            )
            else "unknown"
        )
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
    return Outcome
