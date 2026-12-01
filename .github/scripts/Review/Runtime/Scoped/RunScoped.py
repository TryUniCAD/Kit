import json as JsonTools
from pathlib import Path

from ObjectMap import ObjectMap
from Runtime.ModelArguments import ModelArguments
from Runtime.RunAttempt import RunAttempt
from Validate import ValidateReport


# a bounded scoped assessment must publish its outcome without repeating expensive source exploration
def RunScoped(
    Runtime: dict[str, object], Prompt: str, Timeout: float, Counts: dict[str, int]
) -> None:
    if len(Prompt.encode()) > 1000000:
        raise ValueError("Scoped prompt exceeds its declared byte allowance")
    Current = ModelArguments(Runtime)
    Current[-1:-1] = [
        "-c",
        "mcp_servers.review_source.enabled=false",
        "-c",
        "mcp_servers.review_source.required=false",
    ]
    try:
        _ = RunAttempt(Current, Prompt, Timeout, None, Counts)
    except RuntimeError:
        Usage = ObjectMap(JsonTools.loads(Path("ReviewUsage/Usage.json").read_text()))
        if Usage.get("status") != "budget_exhausted":
            raise
        Context = ObjectMap(
            JsonTools.loads(Path("ReviewInput/Context.json").read_text())
        )
        Evidence = ObjectMap(Context["evidence"])
        ReportPath = Path("ReviewOutput/Report.json")
        if ReportPath.exists():
            try:
                _ = ValidateReport(JsonTools.loads(ReportPath.read_text()), Context)
                return
            except (ValueError, TypeError, KeyError):
                pass
        ReportPath.write_text(
            JsonTools.dumps(
                {
                    "head": Evidence["head_sha"],
                    "base": Evidence["base_sha"],
                    "complete": True,
                    "scope_matches": False,
                    "score": 3,
                    "summary": "Completed budget-limited automation assessment. The declared diff packet was delivered, but the model did not return a reliable semantic verdict within the hard allowance. No automatic approval is issued and no absence of defects is claimed. The retained scope and usage receipts describe the result.",
                    "findings": [],
                }
            )
        )
