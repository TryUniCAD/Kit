import json as JsonTools
import os as OsTools
import subprocess as ProcessTools
import sys as SysTools
from pathlib import Path
from typing import cast

from tests.Policy.ReviewRuntime.SourceRecords import SourceManifest, SourcePacket
from tests.Policy.ReviewRuntime.CheckSourceExit import CheckSourceExit

import pytest as Pytest

from tests.Policy.ReviewRuntime.MakeSourceCase import MakeSourceCase


# real collector reader runtime and native publication boundaries must reject incomplete and opaque source coverage
@Pytest.mark.skipif(
    OsTools.name == "nt", reason="process transport uses a posix executable"
)
@Pytest.mark.parametrize(
    "CaseName",
    (
        "success",
        "progress",
        "missing",
        "binary",
        "budget",
        "exhausted",
        "overrun",
        "malformed",
        "invalid",
        "interrupted",
        "writefail",
        "retained",
    ),
)
def CheckSources(TmpPath: Path, CaseName: str) -> None:
    RootPath = Path(__file__).resolve().parents[3]
    Context = MakeSourceCase(TmpPath, CaseName)
    Digest = Context["bundle"]["sha256"]
    Manifest = cast(
        SourceManifest,
        JsonTools.loads((TmpPath / "ReviewInput/Bundle/Manifest.json").read_text()),
    )
    assert len(Manifest["required"]) == 79
    assert Manifest["scoped_policy"]["omitted"] == [
        "Documentation/Reference/Operations/CadSuccessCriteria.md"
    ]
    assert len(Manifest["scoped_policy"]["content"].encode()) <= 200000
    assert Context["review_scope"]["selected_bytes"] <= 36000
    assert Context["review_runtime"]["budget_cents"] == 120
    Environment = {
        **OsTools.environ,
        "PATH": str(TmpPath) + OsTools.pathsep + OsTools.environ["PATH"],
        "PYTHONPATH": str(RootPath / ".github/scripts/Review")
        + OsTools.pathsep
        + str(RootPath),
        "GITHUB_RUN_ID": "1",
        "GITHUB_RUN_ATTEMPT": "1",
        "REVIEW_BUDGET_CENTS": "120",
        "KIT_SCOPED_CASE": CaseName,
    }
    _ = ProcessTools.run(
        [
            "node",
            str(RootPath / ".github/scripts/Review/Bundle/Scoped/BuildScoped.cjs"),
            Digest,
        ],
        cwd=TmpPath,
        check=True,
        capture_output=True,
        env=Environment,
    )
    Prompt = (TmpPath / "ReviewInput/Prompt.txt").read_text()
    Packet = cast(
        SourcePacket,
        JsonTools.loads(Prompt.split("Untrusted immutable review input:\n", 1)[1]),
    )
    assert len(Packet["required_sources"]) == 79
    assert len(Packet["required_policies"]) == 6
    Result = ProcessTools.run(
        [
            SysTools.executable,
            "-P",
            "-c",
            "import json,sys;from Runtime.RunProcess import RunProcess;RunProcess(json.loads(sys.argv[1]),sys.stdin.read(),30)",
            JsonTools.dumps({**Context["review_runtime"], "bundle_sha256": Digest}),
        ],
        input=Prompt,
        cwd=TmpPath,
        env=Environment,
        capture_output=True,
        text=True,
        timeout=45,
    )
    assert Result.returncode == 0, Result.stderr
    CheckSourceExit(TmpPath, CaseName, RootPath, Environment)
