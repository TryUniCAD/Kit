import json as JsonTools
import os as OsTools
import sys as SysTools
from pathlib import Path


# process verification needs actual transport exits and report files without a live model account
def ScopedReplay() -> None:
    if SysTools.argv[1] in ("exec", "stop"):
        raise SystemExit(1 if SysTools.argv[1] == "exec" else 0)
    assert "mcp_servers.review_source.enabled=false" in SysTools.argv
    assert "mcp_servers.review_source.required=false" in SysTools.argv
    assert "resume" not in SysTools.argv
    Context = JsonTools.loads(Path("ReviewInput/Context.json").read_text())
    CaseName = OsTools.environ["KIT_SCOPED_CASE"]
    Report: dict[str, object] = {
        "head": Context["evidence"]["head_sha"],
        "base": Context["evidence"]["base_sha"],
        "complete": True,
        "scope_matches": True,
        "score": 5 if CaseName == "success" else 3,
        "summary": "Fixture assessed declared diff excerpts only",
        "findings": [],
    }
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
    if CaseName not in ("budget", "token"):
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
    if CaseName != "success":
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
