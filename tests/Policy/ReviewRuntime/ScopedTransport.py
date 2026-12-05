import json as JsonTools
import os as OsTools
import sys as SysTools
import time as TimeTools
from pathlib import Path

from tests.Policy.ReviewRuntime.ReadSourcePages import ReadSourcePages


# process verification needs actual transport exits and report files without a live model account
def ScopedReplay() -> None:
    if SysTools.argv[1] in ("exec", "stop"):
        raise SystemExit(1 if SysTools.argv[1] == "exec" else 0)
    Prompt = SysTools.stdin.read()
    CheckTransport()
    Context = JsonTools.loads(Path("ReviewInput/Context.json").read_text())
    CaseName = OsTools.environ["KIT_SCOPED_CASE"]
    Report: dict[str, object] = {
        "head": Context["evidence"]["head_sha"],
        "base": Context["evidence"]["base_sha"],
        "complete": True,
        "scope_matches": True,
        "score": 5 if CaseName in ("success", "approved") else 3,
        "summary": "Fixture assessed declared diff excerpts only",
        "findings": [],
    }
    IsResume = "resume" in SysTools.argv
    if IsResume:
        assert "Continue the same review" in Prompt
    if CaseName in (
        "malformed",
        "invalid",
        "interrupted",
        "writefail",
        "retained",
        "success",
        "approved",
        "partial",
        "progress",
        "missing",
        "binary",
        "overrun",
    ):
        ReadSourcePages(Context, CaseName, IsResume)
    if CaseName == "progress":
        Report["complete"] = IsResume
    if CaseName in (
        "progress",
        "missing",
        "binary",
        "overrun",
        "malformed",
        "invalid",
        "interrupted",
        "writefail",
        "retained",
    ):
        Report["score"] = 5
    if CaseName in ("malformed", "invalid", "interrupted", "writefail", "retained"):
        Report["complete"] = IsResume
        if not IsResume:
            Report["findings"] = [
                {
                    "priority": "P2",
                    "path": "SourceAA.py",
                    "line": 1,
                    "title": "Earlier blocking finding",
                    "body": "This valid blocking finding must survive the continuation",
                }
            ]
    EmitScopedMut(Report, CaseName)
    if IsResume and CaseName == "writefail":
        Path("ReviewOutput/ValidatedReport.json").mkdir()
    if IsResume and CaseName in ("malformed", "invalid"):
        if CaseName == "invalid":
            Report["head"] = "0" * 40
        _ = Path("ReviewOutput/Report-1.json").write_text(
            '{"complete":' if CaseName == "malformed" else JsonTools.dumps(Report)
        )


# the fake provider verifies the real child process disables expensive transports and context extensions
def CheckTransport() -> None:
    if SysTools.argv[SysTools.argv.index("--output-last-message") + 1] != (
        "/output/Report-1.json"
        if "resume" in SysTools.argv
        else "/output/Report-0.json"
    ):
        raise ValueError("Transport output must match its fixed attempt destination")
    assert "mcp_servers.review_source.enabled=false" not in SysTools.argv
    assert "mcp_servers.review_source.required=true" in SysTools.argv
    if "resume" in SysTools.argv:
        assert (
            SysTools.argv[SysTools.argv.index("resume") + 1]
            == "11111111-1111-1111-1111-111111111111"
        )
    BudgetFlag = next(
        Value for Value in SysTools.argv if Value.startswith("features.rollout_budget=")
    )
    BudgetUnits = int(BudgetFlag.split("limit_tokens=", 1)[1].split(",", 1)[0])
    assert 0 < BudgetUnits <= 1200000
    with Path("TransportCalls.jsonl").open("a") as Receipt:
        _ = Receipt.write(
            JsonTools.dumps(
                {"resume": "resume" in SysTools.argv, "budget_units": BudgetUnits}
            )
            + "\n"
        )
    assert 'model_reasoning_effort="low"' in SysTools.argv
    assert 'service_tier="default"' in SysTools.argv
    assert 'model_provider="scoped"' in SysTools.argv
    Provider = next(
        Value for Value in SysTools.argv if Value.startswith("model_providers.scoped=")
    )
    assert 'name="OpenAI"' in Provider
    assert "requires_openai_auth=true" in Provider
    assert "request_max_retries=0" in Provider
    assert "stream_max_retries=0" in Provider
    assert "model_context_window=872000" in SysTools.argv
    assert "context_management" in SysTools.argv
    assert "token_budget" in SysTools.argv


# fixture report files and process exits exercise finalization without exposing a live account
def EmitScopedMut(Report: dict[str, object], CaseName: str) -> None:
    if CaseName == "blocking":
        Report["findings"] = [
            {
                "priority": "P2",
                "path": "Security.py",
                "line": 1,
                "title": "Retained fixture defect",
                "body": "Blocking fixture finding survives a spending interruption",
            }
        ]
    if CaseName == "timeout":
        TimeTools.sleep(2)
    if CaseName == "provider":
        print("fixture provider unavailable", file=SysTools.stderr, flush=True)
        raise SystemExit(1)
    if CaseName == "partial":
        Report["complete"] = False
    if CaseName not in ("budget", "token", "timeout"):
        Destination = SysTools.argv[SysTools.argv.index("--output-last-message") + 1]
        assert Destination in ("/output/Report-0.json", "/output/Report-1.json")
        _ = (Path("ReviewOutput") / Path(Destination).name).write_text(
            JsonTools.dumps(Report)
        )
    print(
        JsonTools.dumps(
            {
                "type": "thread.started",
                "thread_id": "11111111-1111-1111-1111-111111111111",
            }
        ),
        flush=True,
    )
    if CaseName not in (
        "success",
        "progress",
        "malformed",
        "invalid",
        "retained",
        "writefail",
        *([] if "resume" in SysTools.argv else ["interrupted"]),
        "missing",
        "binary",
        "overrun",
        "partial",
        "exhausted",
    ):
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
                    "input_tokens": (
                        1300000 if CaseName in ("exhausted", "overrun") else 100
                    ),
                    "cached_input_tokens": 0,
                    "output_tokens": 100,
                },
            }
        ),
        flush=True,
    )


if __name__ == "__main__":
    ScopedReplay()
