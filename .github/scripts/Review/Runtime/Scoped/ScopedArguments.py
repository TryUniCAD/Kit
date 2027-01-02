from Runtime.ModelArguments import ModelArguments


# one immutable review packet needs no websocket upgrade or session continuation
def ScopedArguments(Runtime: dict[str, object], RunUnits: int) -> list[str]:
    if Runtime["reasoning_effort"] not in ("low", "medium"):
        raise ValueError("Invalid scoped reasoning effort")
    Current = ModelArguments(
        {
            **Runtime,
            "budget_units": RunUnits,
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
            + "supports_websockets=false}"
        ),
        "-c",
        "model_context_window=872000",
        "--disable",
        "unbounded_connection_retries",
        "--disable",
        "context_management",
        "--disable",
        "token_budget",
    ]
    return Current
