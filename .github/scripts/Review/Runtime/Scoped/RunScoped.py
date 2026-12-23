import json as JsonTools
from pathlib import Path

from ObjectMap import ObjectMap
from Runtime.ModelArguments import ModelArguments
from Runtime.RunAttempt import RunAttempt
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
        Current = ModelArguments(
            {
                **Runtime,
                "budget_units": Budget["run_units"],
                "reasoning_effort": "low",
                "service_tier": "default",
            }
        )
        Current[-1:-1] = [
            "-c",
            "mcp_servers.review_source.enabled=false",
            "-c",
            "mcp_servers.review_source.required=false",
            "-c",
            'model_provider="scoped"',
            "-c",
            (
                'model_providers.scoped={name="OpenAI",requires_openai_auth=true,'
                + 'wire_api="responses",request_max_retries=0,stream_max_retries=0,'
                + "supports_websockets=true}"
            ),
            "-c",
            "model_context_window=872000",
            "--disable",
            "context_management",
            "--disable",
            "token_budget",
        ]
        _ = RunAttempt(Current, Prompt, Timeout, None, Counts)
    except TimeoutError:
        FinishScoped(Context, "timeout")
        return
    except Exception as ErrorInfo:
        Reason = "failed"
        if str(ErrorInfo) in {
            "Review runtime failed: account authentication was rejected",
            "Review runtime failed: account refresh failed",
            "Review runtime failed: account refresh token was already rotated",
        }:
            Reason = "authentication"
        elif str(ErrorInfo) in {
            "Review runtime failed: account service connection failed",
            "Review runtime failed: account service rate limit was reached",
            "Review runtime failed: account service quota was reached",
            "Review runtime failed: requested model is unavailable",
        }:
            Reason = "unavailable"
        FinishScoped(Context, Reason)
        return
    FinishScoped(Context, "model_returned")
