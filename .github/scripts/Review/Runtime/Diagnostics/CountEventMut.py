import json as JsonTools

from Runtime.FailureKind import FailureKind


# fixed error code categories preserve diagnostics without retaining provider text
def CountFailureMut(Event: dict[str, object], Counts: dict[str, int]) -> None:
    ErrorData = Event.get("error")
    TurnData = Event.get("turn")
    if not isinstance(ErrorData, dict) and isinstance(TurnData, dict):
        ErrorData = TurnData.get("error")
    ErrorCode = ErrorData.get("code") if isinstance(ErrorData, dict) else None
    Category = (
        {
            "model_not_found": "model_unavailable",
            "rate_limit_exceeded": "rate_limited",
            "invalid_api_key": "authentication",
            "invalid_request_error": "invalid_request",
            "server_error": "server",
        }.get(ErrorCode, "unknown")
        if type(ErrorCode) is str
        else "unknown"
    )
    Counts["failure_event_" + Category] += 1


# unknown names and arbitrary strings must never become diagnostic keys or values
def CountEventMut(Payload: bytes, Counts: dict[str, int]) -> None:
    try:
        Event = JsonTools.loads(Payload)
    except (ValueError, RecursionError):
        Counts["invalid_lines"] += 1
        return
    if not isinstance(Event, dict):
        Counts["invalid_lines"] += 1
        return
    EventType = Event.get("type")
    if EventType not in (
        "thread.started",
        "turn.started",
        "turn.completed",
        "turn.failed",
        "item.started",
        "item.updated",
        "item.completed",
        "error",
    ):
        Counts["unknown_events"] += 1
        return
    Counts[EventType] += 1
    if EventType in ("error", "turn.failed"):
        CountFailureMut(Event, Counts)
        Failure = Event.get("error") if EventType == "turn.failed" else Event
        if isinstance(Failure, dict) and isinstance(Failure.get("message"), str):
            Counts["failure." + FailureKind(Failure["message"])] = 1
    elif EventType == "turn.completed" and isinstance(Event.get("usage"), dict):
        for Field in (
            "input_tokens",
            "cached_input_tokens",
            "cache_write_input_tokens",
            "output_tokens",
            "reasoning_output_tokens",
        ):
            Value = Event["usage"].get(Field)
            if type(Value) is int and 0 <= Value <= 10**12:
                Counts[Field] += Value
    ItemData = Event.get("item")
    if EventType != "item.completed" or not isinstance(ItemData, dict):
        return
    Counts["agent_messages"] += int(ItemData.get("type") == "agent_message")
    if ItemData.get("type") == "mcp_tool_call":
        Counts["tool_calls"] += 1
        Counts["tool_failures"] += int(ItemData.get("status") == "failed")
