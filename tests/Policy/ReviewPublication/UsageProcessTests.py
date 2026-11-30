import json as JsonTools
import os as OsTools
import subprocess as ProcessTools
import sys as SysTools
import tempfile as TempTools
from pathlib import Path
from typing import cast

import pytest as Pytest


# real child-process failures must retain safe usage without counting cached or reasoning tokens twice
@Pytest.mark.parametrize(
    "CaseName", ("success", "failed", "truncated", "invalid", "livebudget")
)
def CheckUsageFlow(CaseName: str) -> None:
    RootPath = Path(__file__).resolve().parents[3]
    UsageData = {
        "input_tokens": 100,
        "cached_input_tokens": 80,
        "output_tokens": 12,
        "reasoning_output_tokens": 4,
    }
    if CaseName == "invalid":
        UsageData["input_tokens"] = -1
    Events: list[dict[str, object]] = [
        {"type": "thread.started", "thread_id": "12345678-1234-1234-1234-123456789abc"},
        {"type": "item.completed", "item": {"text": "private account sentinel"}},
        {"type": "turn.completed", "usage": UsageData},
    ]
    with TempTools.TemporaryDirectory() as TempName:
        WorkPath = Path(TempName)
        if CaseName == "livebudget":
            TracePath = WorkPath / "ReviewAuth/sessions"
            TracePath.mkdir(parents=True)
            TraceData = {**UsageData, "input_tokens": 300000}
            (TracePath / "Trace.jsonl").write_text(
                JsonTools.dumps(
                    {
                        "type": "event_msg",
                        "payload": {
                            "type": "token_count",
                            "info": {"total_token_usage": TraceData},
                        },
                    }
                )
                + "\n"
            )
            DockerPath = WorkPath / "docker"
            DockerPath.write_text("#!/bin/sh\nexit 0\n")
            DockerPath.chmod(0o700)
        Producer = WorkPath / "Client.py"
        Producer.write_text(
            "import sys\nsys.stdout.write("
            + repr(
                "\n".join(JsonTools.dumps(Event) for Event in Events)
                + ("" if CaseName == "truncated" else "\n")
            )
            + ")\nsys.exit("
            + ("1" if CaseName == "failed" else "0")
            + ")\n"
        )
        if CaseName == "livebudget":
            Producer.write_text("import time\ntime.sleep(30)\n")
        Result = ProcessTools.run(
            [
                SysTools.executable,
                "-c",
                "import sys;from Runtime.RunAttempt import RunAttempt\ntry: RunAttempt([sys.executable,sys.argv[1],'--name','kit-review-budget-fixture'],'',10,None)\nexcept RuntimeError: pass",
                str(Producer),
            ],
            cwd=WorkPath,
            env={
                **OsTools.environ,
                "PYTHONPATH": str(RootPath / ".github/scripts/Review"),
                "PATH": str(WorkPath) + OsTools.pathsep + OsTools.environ["PATH"],
            },
            capture_output=True,
            text=True,
            check=False,
            timeout=20,
        )
        assert Result.returncode == 0, Result.stderr
        UsageText = (WorkPath / "ReviewUsage/Usage.json").read_text()
        Report = cast(dict[str, object], JsonTools.loads(UsageText))
    assert "private account sentinel" not in UsageText
    Attempts = cast(list[dict[str, object]], Report["attempts"])
    assert len(Attempts) == 1
    assert Attempts[0]["usage_complete"] is (CaseName == "success")
    assert Report["reported_input_tokens"] == (
        0
        if CaseName in ("truncated", "invalid")
        else 300000 if CaseName == "livebudget" else 100
    )
    if CaseName == "livebudget":
        assert Report["status"] == "budget_exhausted"
        assert Report["usage_source"] == "session_token_count"
    assert Report["reported_output_tokens"] == (
        0 if CaseName in ("truncated", "invalid") else 12
    )
