import json as JsonTools
import os as OsTools
import sys as SysTools
import time as TimeTools
from pathlib import Path


# a process transport fixture exercises production capture without a model account or docker daemon
def ReplayDocker() -> None:
    if SysTools.argv[1] == "stop":
        return
    assert "--json" in SysTools.argv
    assert "--output-schema" in SysTools.argv
    assert SysTools.argv[SysTools.argv.index("--model") + 1] == "gpt-6.1-terra"
    CaseName = OsTools.environ["KIT_DIAGNOSTIC_CASE"]
    Secret = "fixture credential must never survive"
    Events = [
        {"type": "thread.started", "thread_id": Secret},
        {"type": "turn.started", "token": Secret},
        {
            "type": "item.completed",
            "item": {
                "type": "mcp_tool_call",
                "server": Secret,
                "tool": Secret,
                "arguments": {"authorization": Secret},
                "result": Secret,
                "status": "completed",
            },
        },
        {"type": Secret, "message": Secret},
        {"type": "item.completed", "item": {"type": "agent_message", "text": Secret}},
    ]
    if CaseName == "failure":
        Events += [{"type": "turn.failed", "error": {"message": Secret}}]
    elif CaseName != "timeout":
        Events += [
            {
                "type": "turn.completed",
                "usage": {
                    "input_tokens": 17,
                    "cached_input_tokens": 3,
                    "output_tokens": 9,
                    "reasoning_output_tokens": 4,
                    "token": Secret,
                },
            }
        ]
        _ = Path("ReviewOutput/Report.json").write_text('{"complete":false}')
    for Event in Events:
        print(JsonTools.dumps(Event), flush=True)
    print(Secret + "x" * 1048576, flush=True)
    print("invalid json " + Secret, flush=True)
    print(Secret, file=SysTools.stderr, flush=True)
    if CaseName == "timeout":
        TimeTools.sleep(30)
    if CaseName == "failure":
        raise SystemExit(7)


if __name__ == "__main__":
    ReplayDocker()
