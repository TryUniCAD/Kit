import json as JsonTools
import subprocess as ProcessTools
import sys as SysTools
from pathlib import Path
from typing import cast

from tests.Policy.ReviewRuntime.SourceRecords import (
    SourcePreview,
    SourceCall,
    SourceUsage,
    SourceDiag,
)


# native verdicts and real usage counters must preserve the selected scoped code and complete planning contract after transport execution
def CheckSourceExit(
    TmpPath: Path, CaseName: str, RootPath: Path, Environment: dict[str, str]
) -> None:
    Report = cast(
        dict[str, object],
        JsonTools.loads((TmpPath / "ReviewOutput/Report.json").read_text()),
    )
    assert Report["complete"] is (
        CaseName
        in (
            "success",
            "progress",
            "missing",
            "binary",
            "overrun",
            "exhausted",
            "interrupted",
            "retained",
        )
    )
    Preview = ProcessTools.run(
        [
            SysTools.executable,
            "-P",
            str(RootPath / ".github/scripts/Review/Publication/BuildReview.py"),
            "ReviewInput/Context.json",
            "ReviewOutput/Report.json",
            "Files.json",
        ],
        cwd=TmpPath,
        env=Environment,
        capture_output=True,
        text=True,
        timeout=30,
    )
    assert Preview.returncode == 0, Preview.stderr
    Payload = cast(SourcePreview, JsonTools.loads(Preview.stdout))
    assert Payload["eligible"] is (
        CaseName in ("success", "progress", "missing", "binary", "overrun")
    )
    assert Payload["review"]["event"] == (
        "REQUEST_CHANGES"
        if CaseName in ("malformed", "invalid", "interrupted", "writefail", "retained")
        else (
            "APPROVE"
            if CaseName in ("success", "progress", "missing", "binary", "overrun")
            else "COMMENT"
        )
    )
    Calls = [
        cast(SourceCall, JsonTools.loads(LineText))
        for LineText in (TmpPath / "TransportCalls.jsonl").read_text().splitlines()
    ]
    assert len(Calls) == (
        2
        if CaseName
        in (
            "progress",
            "malformed",
            "invalid",
            "interrupted",
            "writefail",
            "retained",
        )
        else 1
    )
    assert [CallData["resume"] for CallData in Calls] == (
        [False, True] if len(Calls) == 2 else [False]
    )
    assert all(0 < CallData["budget_units"] <= 1200000 for CallData in Calls)
    Usage = cast(
        SourceUsage, JsonTools.loads((TmpPath / "ReviewUsage/Usage.json").read_text())
    )
    assert Usage["review_budget_cents"] == 120
    if len(Calls) == 2:
        FirstUsage = Usage["attempts"][0]["turns"][0]
        FirstCost = (
            (FirstUsage["input_tokens"] - FirstUsage["cached_input_tokens"]) * 1000
            + FirstUsage["cached_input_tokens"] * 50
            + FirstUsage["output_tokens"] * 5000
        )
        assert Calls[1]["budget_units"] == (1200000000 - FirstCost) // 1000
    Diagnostic = cast(
        SourceDiag,
        JsonTools.loads((TmpPath / "ReviewOutput/Diagnostics.json").read_text()),
    )
    assert Diagnostic["source_delivery"]["fully_read_sources"] == (
        79
        if CaseName
        in (
            "success",
            "progress",
            "binary",
            "overrun",
            "malformed",
            "invalid",
            "interrupted",
            "writefail",
            "retained",
        )
        else 39 if CaseName == "missing" else 0
    )
    assert (TmpPath / "ReviewCoverage/Missing.json").is_file()
    if CaseName in ("exhausted", "overrun"):
        assert Usage["execution_status"] == "budget_exhausted"
        assert Usage["base_api_equivalent_nano_usd"] >= 1200000000
    if CaseName in ("malformed", "invalid", "interrupted", "writefail", "retained"):
        Earlier = JsonTools.loads((TmpPath / "ReviewOutput/Report-0.json").read_text())
        assert Report["findings"] == Earlier["findings"]
        assert "Earlier blocking finding" in Payload["review"]["body"]
        assert "No findings reported" not in Payload["review"]["body"]
