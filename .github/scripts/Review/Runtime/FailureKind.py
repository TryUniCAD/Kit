# only fixed categories may leave the private client event stream or error log
def FailureKind(Message: str) -> str:
    Detail = Message[:65536].casefold()
    for Reason, Markers in (
        (
            "interrupted",
            (
                "session budget",
                "budget exceeded",
                "token budget exhausted",
                "rollout budget exhausted",
            ),
        ),
        (
            "authentication",
            (
                "refresh token",
                "refresh_token",
                "401 unauthorized",
                "status 401",
                "invalid_api_key",
                "token_expired",
                "authentication failed",
                "please log in",
                "please sign in",
            ),
        ),
        (
            "model",
            (
                "model_not_found",
                "model is not supported",
                "model is unavailable",
                "does not have access to model",
            ),
        ),
        ("access", ("403 forbidden", "status 403", "insufficient permissions")),
        (
            "context",
            (
                "context_length_exceeded",
                "context window",
                "request too large",
                "413 payload too large",
                "input is too long",
            ),
        ),
        (
            "limited",
            (
                "rate limit",
                "rate_limit",
                "usage limit",
                "usage_limit",
                "429 too many requests",
                "status 429",
                "quota",
            ),
        ),
        (
            "configuration",
            (
                "unknown feature",
                "unexpected argument",
                "invalid_request_error",
                "400 bad request",
                "status 400",
                "not supported",
            ),
        ),
        (
            "certificate",
            ("unknownissuer", "certificate verify failed", "invalid peer certificate"),
        ),
        (
            "connection",
            (
                "error sending request",
                "connection refused",
                "connection reset",
                "failed to connect",
                "websocket error",
                "stream disconnected",
                "dns error",
            ),
        ),
        (
            "unavailable",
            (
                "server_error",
                "internal server error",
                "bad gateway",
                "service unavailable",
                "gateway timeout",
                "server is overloaded",
            ),
        ),
    ):
        if any(Marker in Detail for Marker in Markers):
            return Reason
    return "failed"
