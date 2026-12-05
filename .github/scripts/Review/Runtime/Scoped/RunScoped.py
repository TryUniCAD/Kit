import json as JsonTools
from pathlib import Path

from ObjectMap import ObjectMap
from Runtime.RunSourceTurns import RunSourceTurns
from Runtime.Scoped.FinishScoped import FinishScoped


# preflight fits one cheap assessment before execution and always finalizes its declared outcome
def RunScoped(
    Runtime: dict[str, object], Prompt: str, Timeout: float, Counts: dict[str, int]
) -> None:
    Context = ObjectMap(JsonTools.loads(Path("ReviewInput/Context.json").read_text()))
    Budget = ObjectMap(ObjectMap(Context["review_scope"])["budget"])
    if not Budget["can_run"]:
        FinishScoped(Context, "context_bound")
        return
    if len(Prompt.encode()) > int(str(Budget["prompt_limit_bytes"])):
        FinishScoped(Context, "preflight_mismatch")
        return
    try:
        RunSourceTurns(
            {
                **Runtime,
                "budget_units": Budget["run_units"],
                "reasoning_effort": "low",
                "service_tier": "default",
            },
            Prompt,
            Timeout,
            Counts,
        )
    except Exception as ErrorInfo:
        FinishScoped(Context, type(ErrorInfo).__name__)
        return
    FinishScoped(Context, "model_returned")
