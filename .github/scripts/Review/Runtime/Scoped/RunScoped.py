import json as JsonTools
from pathlib import Path

from ObjectMap import ObjectMap
from Runtime.RunAttempt import RunAttempt
from Runtime.Scoped.FinishScoped import FinishScoped
from Runtime.Scoped.SafeCategory import SafeCategory
from Runtime.Scoped.ReviewFailures import KReviewFailures
from Runtime.Scoped.ScopedArguments import ScopedArguments


# preflight binds one attempt to the prepared scope and keeps private client errors out of the report
def RunScoped(
    Runtime: dict[str, object], Prompt: str, Timeout: float, Counts: dict[str, int]
) -> str:
    Context = ObjectMap(JsonTools.loads(Path("ReviewInput/Context.json").read_text()))
    Budget = ObjectMap(ObjectMap(Context["review_scope"])["budget"])
    if not Budget["can_run"]:
        return FinishScoped(Context, "context_bound")
    if len(Prompt.encode()) > int(str(Budget["prompt_limit_bytes"])):
        return FinishScoped(Context, "preflight_mismatch")
    Category = None
    try:
        Current = ScopedArguments(Runtime, int(str(Budget["run_units"])))
        _ = RunAttempt(Current, Prompt, Timeout, None, Counts)
        Reason = "model_returned"
    except TimeoutError:
        return FinishScoped(Context, "timeout", "timeout")
    except Exception as ErrorInfo:
        Category = SafeCategory(ErrorInfo, Counts)
        Reason = "failed"
    return FinishScoped(
        Context,
        next(
            (
                KindName
                for KindName in KReviewFailures
                if Counts.get("failure." + KindName)
            ),
            Reason,
        ),
        Category,
    )
