# only fixed diagnostic categories may cross the private runtime boundary
def SafeCategory(ErrorInfo: Exception, Counts: dict[str, int]) -> str:
    if type(ErrorInfo) is RuntimeError:
        Category = {
            "Review runtime failed: review spending budget exhausted": "budget_exhausted",
            "Review runtime failed: account refresh token was already rotated": "refresh_rotated",
            "Review runtime failed: account refresh failed": "refresh_failed",
            "Review runtime failed: account authentication was rejected": "authentication",
            "Review runtime failed: requested model is unavailable": "model_unavailable",
            "Review runtime failed: requested capability is unsupported": "unsupported_capability",
            "Review runtime failed: runtime feature configuration was rejected": "feature_rejected",
            "Review runtime failed: runtime command configuration was rejected": "command_rejected",
            "Review runtime failed: runtime filesystem or sandbox permission was denied": "permission_denied",
            "Review runtime failed: linux sandbox initialization failed": "sandbox_failed",
            "Review runtime failed: container operation was denied": "container_denied",
            "Review runtime failed: runtime certificate authority is unavailable": "certificate_authority",
            "Review runtime failed: runtime certificate verification failed": "certificate_failed",
            "Review runtime failed: account service connection failed": "connection_failed",
            "Review runtime failed: account service rate limit was reached": "rate_limited",
            "Review runtime failed: account service quota was reached": "quota_reached",
            "Review paused at its API-equivalent spending limit": "budget_exhausted",
        }.get(str(ErrorInfo))
        if Category is not None:
            return Category
    if type(ErrorInfo) is TimeoutError:
        return "timeout"
    if Counts.get("failure_event_unknown", 0):
        return "unknown"
    Found = [
        CategoryName
        for CategoryName in (
            "model_unavailable",
            "rate_limited",
            "authentication",
            "invalid_request",
            "server",
        )
        if Counts.get("failure_event_" + CategoryName, 0)
    ]
    return Found[0] if len(Found) == 1 else "unknown"
