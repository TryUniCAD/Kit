import json as JsonTools
import os as OsTools
import sys as SysTools
import time as TimeTools
from pathlib import Path


# process verification needs actual transport exits and report files without a live model account
def ScopedReplay() -> None:
    if SysTools.argv[1] in ("exec", "stop"):
        raise SystemExit(1 if SysTools.argv[1] == "exec" else 0)
    Context = JsonTools.loads(Path("ReviewInput/Context.json").read_text())
    CheckTransport("medium" if Context["review_scope"]["high_risk"] else "low")
    CaseName = OsTools.environ["KIT_SCOPED_CASE"]
    if CaseName in (
        "provider",
        "authentication",
        "connection",
        "limited",
        "model",
        "context",
        "service",
        "configuration",
        "certificate",
        "denied",
    ):
        FailAttempt(CaseName)
    Report: dict[str, object] = {
        "head": Context["evidence"]["head_sha"],
        "base": Context["evidence"]["base_sha"],
        "complete": True,
        "scope_matches": True,
        "score": 5 if CaseName in ("success", "approved", "partial") else 3,
        "summary": "The permission check rejects unauthorized writes. This is a budget-sized diff review.",
        "findings": [],
    }
    EmitScopedMut(Report, CaseName)


# the fake provider verifies the real child process disables expensive transports and context extensions
def CheckTransport(EffortName: str) -> None:
    assert "mcp_servers.review_source.enabled=false" in SysTools.argv
    assert "mcp_servers.review_source.required=false" in SysTools.argv
    assert "resume" not in SysTools.argv
    assert SysTools.argv[SysTools.argv.index("--model") + 1] == "gpt-6.1-terra"
    assert f'model_reasoning_effort="{EffortName}"' in SysTools.argv
    assert 'service_tier="default"' in SysTools.argv
    assert 'model_provider="scoped"' in SysTools.argv
    Provider = next(
        Value for Value in SysTools.argv if Value.startswith("model_providers.scoped=")
    )
    assert 'name="OpenAI"' in Provider
    assert "requires_openai_auth=true" in Provider
    assert "request_max_retries=0" in Provider
    assert "stream_max_retries=0" in Provider
    assert "supports_websockets=false" in Provider
    assert "base_url" not in Provider
    assert "model_context_window=872000" in SysTools.argv
    for Feature in (
        "unbounded_connection_retries",
        "context_management",
        "token_budget",
    ):
        assert SysTools.argv[SysTools.argv.index(Feature) - 1] == "--disable"


# an empty output file and private error events reproduce a failed client turn before any reviewer message
def FailAttempt(CaseName: str) -> None:
    Message = {
        "provider": "private service details",
        "authentication": "401 Unauthorized private service details",
        "connection": "error sending request private service details",
        "limited": "429 Too Many Requests private service details",
        "model": "model_not_found private service details",
        "context": "context_length_exceeded private service details",
        "service": "503 Service Unavailable private service details",
        "configuration": "invalid_request_error private service details",
        "certificate": "invalid peer certificate private service details",
        "denied": "403 Forbidden private service details",
    }[CaseName]
    Path("ReviewOutput/Report.json").touch()
    print(
        JsonTools.dumps(
            {
                "type": "thread.started",
                "thread_id": "11111111-1111-1111-1111-111111111111",
            }
        )
    )
    print(JsonTools.dumps({"type": "turn.started"}))
    print(
        JsonTools.dumps(
            {
                "type": "item.completed",
                "item": {"type": "error", "message": "private service details"},
            }
        )
    )
    if CaseName == "authentication":
        print(Message, file=SysTools.stderr)
    elif CaseName != "connection":
        print(JsonTools.dumps({"type": "error", "message": Message}))
    print(
        JsonTools.dumps(
            {
                "type": "turn.failed",
                "error": {
                    "message": (
                        Message
                        if CaseName != "authentication"
                        else "private service details"
                    )
                },
            }
        )
    )
    raise SystemExit(1)


# fixture report files and process exits exercise finalization without exposing a live account
def EmitScopedMut(Report: dict[str, object], CaseName: str) -> None:
    if CaseName == "http_failure":
        print(
            JsonTools.dumps({"type": "error", "message": "fixture credential"}),
            flush=True,
        )
        print(
            JsonTools.dumps(
                {"type": "turn.failed", "error": {"message": "fixture credential"}}
            ),
            flush=True,
        )
        raise SystemExit(1)
    if CaseName == "blocking":
        Report["summary"] = "The write path bypasses the permission check."
        Report["findings"] = [
            {
                "priority": "P2",
                "path": "Security.py",
                "line": 1,
                "title": "Retained fixture defect",
                "body": "An unauthorized caller can replace an existing record.",
            }
        ]
    if CaseName == "timeout":
        TimeTools.sleep(2)
    if CaseName in ("category", "event_category", "malicious_category"):
        ErrorCode = (
            "model_not_found"
            if CaseName != "malicious_category"
            else "model_not_found fixture credential"
        )
        print(
            JsonTools.dumps(
                {
                    "type": "error",
                    "error": {"code": ErrorCode, "message": "fixture credential"},
                }
            ),
            flush=True,
        )
        print(
            (
                "model_not_found fixture credential"
                if CaseName == "category"
                else "fixture credential"
            ),
            file=SysTools.stderr,
            flush=True,
        )
        raise SystemExit(1)
    if CaseName == "partial":
        Report["complete"] = False
        Report["summary"] = "Could not verify the permission check in the caller."
    if CaseName == "invalid":
        Report["head"] = "0" * 40
    if CaseName == "unsupported":
        Report["summary"] = "The write path needs verification in the caller."
    if CaseName not in ("budget", "token", "timeout", "missing"):
        _ = Path("ReviewOutput/Report.json").write_text(JsonTools.dumps(Report))
    print(
        JsonTools.dumps(
            {
                "type": "thread.started",
                "thread_id": "11111111-1111-1111-1111-111111111111",
            }
        ),
        flush=True,
    )
    if CaseName not in ("success", "missing", "invalid", "unsupported"):
        print(
            (
                "token budget exhausted"
                if CaseName == "token"
                else "session budget exceeded"
            ),
            file=SysTools.stderr,
            flush=True,
        )
        raise SystemExit(1)
    print(
        JsonTools.dumps(
            {
                "type": "turn.completed",
                "usage": {
                    "input_tokens": 100,
                    "cached_input_tokens": 0,
                    "output_tokens": 100,
                },
            }
        ),
        flush=True,
    )


if __name__ == "__main__":
    ScopedReplay()
