import hashlib as HashTools
import json as JsonTools
import os as OsTools
import shutil as ShellTools
import subprocess as ProcessTools
import sys as SysTools
import tempfile as TempTools
from pathlib import Path

# the hosted runner layout is rebuilt from these real repository sources
KRootPath = Path(__file__).resolve().parents[3]

# recording programs replace docker and gh so the real scripts run without credentials or network access
KRecorderText = """import json, os, sys
Arguments = sys.argv[1:]
with open(os.environ["RECORD_LOG"], "a") as LogFile:
    LogFile.write(json.dumps({"tool": os.path.basename(sys.argv[0]), "args": Arguments, "input": sys.stdin.read()}) + "\\n")
for Index, Value in enumerate(Arguments):
    if Value.startswith("type=bind,") and ",dst=/coverage" in Value:
        Source = Value.split("src=", 1)[1].split(",dst=", 1)[0]
        with open(os.path.join(Source, "Reads.jsonl"), "w") as ReceiptFile:
            ReceiptFile.write(os.environ["RECORD_RECEIPT"])
    if Value.startswith("type=bind,") and ",dst=/output" in Value:
        Source = Value.split("src=", 1)[1].split(",dst=", 1)[0]
        with open(os.path.join(Source, "Report.json"), "w") as ReportFile:
            ReportFile.write(os.environ["RECORD_REPORT"])
"""

# the account file content is synthetic so persistence can be checked byte for byte
KAuthText = JsonTools.dumps(
    {"auth_mode": "chatgpt", "tokens": {"refresh_token": "layout"}}
)

# the model report must match the context revisions so validation exercises its accepting path
KReport: dict[str, object] = {
    "head": "a" * 40,
    "base": "b" * 40,
    "complete": True,
    "scope_matches": True,
    "score": 4,
    "summary": "Hosted layout smoke",
    "findings": [],
}


# the github runner keeps the checkout at work repo repo and file commands under work temp
def BuildLayout(TempPath: Path) -> tuple[Path, Path, dict[str, str]]:
    CheckoutPath = (TempPath / "work" / "Kit" / "Kit").resolve()
    RunnerPath = TempPath / "work" / "_temp"
    for SourceName in (".github/scripts/Review", ".agents/skills/standard-pr-practice"):
        _ = ShellTools.copytree(KRootPath / SourceName, CheckoutPath / SourceName)
    (RunnerPath / "_github_workflow").mkdir(parents=True)
    (RunnerPath / "_runner_file_commands").mkdir()
    (TempPath / "tools").mkdir()
    for ToolName in ("docker", "gh"):
        _ = (TempPath / "tools" / ToolName).write_text(
            f"#!{SysTools.executable}\n{KRecorderText}"
        )
        (TempPath / "tools" / ToolName).chmod(0o755)
    _ = (RunnerPath / "_github_workflow/event.json").write_text("{}")
    (CheckoutPath / "ReviewInput").mkdir()
    BundlePath = CheckoutPath / "ReviewInput/Bundle"
    BundlePath.mkdir()
    SourceBytes = b"layout source\n"
    SourceHash = HashTools.sha256(SourceBytes).hexdigest()
    ManifestBytes = JsonTools.dumps(
        {
            "generated_unverified": [],
            "required": ["source"],
            "entries": [{"id": "source", "type": "blob", "oid": "source"}],
            "blobs": {"source": {"sha256": SourceHash, "bytes": len(SourceBytes)}},
        }
    ).encode()
    BundleHash = HashTools.sha256(ManifestBytes).hexdigest()
    _ = (BundlePath / "Manifest.json").write_bytes(ManifestBytes)
    _ = (BundlePath / "Source.py").write_bytes(SourceBytes)
    (BundlePath / "Manifest.json").chmod(0o444)
    (BundlePath / "Source.py").chmod(0o444)
    BundlePath.chmod(0o555)
    _ = (CheckoutPath / "ReviewInput/Context.json").write_text(
        JsonTools.dumps(
            {
                "evidence": {"head_sha": "a" * 40, "base_sha": "b" * 40},
                "files": [{"path": "Source.py"}],
                "bundle": {"sha256": BundleHash},
                "review_runtime": {
                    "model": "gpt-6.1-terra",
                    "reasoning_effort": "low",
                    "service_tier": "priority",
                },
            }
        )
    )
    return (
        CheckoutPath,
        RunnerPath,
        {
            **OsTools.environ,
            "PATH": f"{TempPath / 'tools'}{OsTools.pathsep}{OsTools.environ['PATH']}",
            "RUNNER_TEMP": str(RunnerPath),
            "GITHUB_EVENT_NAME": "schedule",
            "GITHUB_EVENT_PATH": str(RunnerPath / "_github_workflow/event.json"),
            "GITHUB_OUTPUT": str(RunnerPath / "_runner_file_commands/set_output_1"),
            "GITHUB_REPOSITORY": "TryUniCAD/Kit",
            "GITHUB_RUN_ID": "123",
            "GITHUB_RUN_ATTEMPT": "1",
            "CODEX_AUTH_JSON": KAuthText,
            "RECORD_LOG": str(TempPath / "Calls.jsonl"),
            "RECORD_REPORT": JsonTools.dumps(KReport),
            "RECORD_RECEIPT": JsonTools.dumps({"manifest": BundleHash})
            + "\n"
            + JsonTools.dumps(
                {
                    "id": "source",
                    "sha256": SourceHash,
                    "start": 0,
                    "end": len(SourceBytes),
                }
            )
            + "\n",
        },
    )


# each review step runs as its own process exactly as the workflow invokes it
def RunStep(
    CheckoutPath: Path, Environment: dict[str, str], StepArgs: list[str]
) -> ProcessTools.CompletedProcess[str]:
    return ProcessTools.run(
        [
            SysTools.executable,
            str(CheckoutPath / ".github/scripts/Review" / StepArgs[0]),
            *StepArgs[1:],
        ],
        cwd=CheckoutPath,
        env=Environment,
        capture_output=True,
        text=True,
        check=False,
        timeout=60,
    )


# every hosted review step must resolve its event output credential and report paths inside the github runner layout
def CheckLayout() -> None:
    with TempTools.TemporaryDirectory() as TempName:
        CheckoutPath, _, Environment = BuildLayout(Path(TempName))
        Refused = RunStep(CheckoutPath, Environment, ["Admit.py"])
        assert Refused.returncode != 0
        assert "escapes its fixed workspace roots" in Refused.stderr
        assert not Path(Environment["GITHUB_OUTPUT"]).exists()
        LocalEvent = CheckoutPath / "FixtureEvent.json"
        _ = LocalEvent.write_text("{}")
        Environment["GITHUB_EVENT_PATH"] = str(LocalEvent)
        Environment["GITHUB_OUTPUT"] = str(CheckoutPath / "FixtureOutput.txt")
        for StepArgs in (
            ["Admit.py"],
            ["RunModel.py"],
            ["Validate.py", "ReviewOutput/Report.json", "ReviewInput/Context.json"],
        ):
            Result = RunStep(CheckoutPath, Environment, StepArgs)
            assert Result.returncode == 0, (StepArgs, Result.stderr)
        AuthFile = CheckoutPath / "ReviewAuth/auth.json"
        assert AuthFile.read_text() == KAuthText
        assert AuthFile.stat().st_mode & 0o777 == 0o600
        Result = RunStep(CheckoutPath, Environment, ["SaveAuth.py"])
        assert Result.returncode == 0, Result.stderr
        assert not AuthFile.exists()
        OutputText = Path(Environment["GITHUB_OUTPUT"]).read_text()
        assert OutputText == "allowed=false\n"
        AssertCalls(CheckoutPath, Environment)
        AssertSymlink(CheckoutPath, Environment, AuthFile, Path(TempName))


# the recorded process calls must retain isolated mounts and persist only the synthetic account
def AssertCalls(CheckoutPath: Path, Environment: dict[str, str]) -> None:
    Records = [
        JsonTools.loads(LogLine)
        for LogLine in Path(Environment["RECORD_LOG"]).read_text().splitlines()
    ]
    assert [Record["tool"] for Record in Records] == ["docker", "gh"]
    AuthMount = f"type=bind,src={CheckoutPath / 'ReviewAuth'},dst=/auth"
    assert AuthMount in Records[0]["args"]
    assert (
        f"type=bind,src={CheckoutPath / 'ReviewInput/Bundle'},dst=/sources,readonly"
        in Records[0]["args"]
    )
    assert (
        f"type=bind,src={CheckoutPath / 'ReviewCoverage'},dst=/coverage"
        in Records[0]["args"]
    )
    assert Records[1]["args"][:3] == ["secret", "set", "CODEX_AUTH_JSON"]
    assert Records[1]["input"] == KAuthText


# authentication storage must not follow a symlink outside the checkout
def AssertSymlink(
    CheckoutPath: Path, Environment: dict[str, str], AuthFile: Path, TempPath: Path
) -> None:
    AuthFile.parent.rmdir()
    OutsidePath = TempPath / "elsewhere"
    OutsidePath.mkdir()
    AuthFile.parent.symlink_to(OutsidePath, target_is_directory=True)
    Result = RunStep(CheckoutPath, Environment, ["RunModel.py"])
    assert Result.returncode != 0
    assert not list(OutsidePath.iterdir())
    assert "FileExistsError" in Result.stderr, Result.stderr
