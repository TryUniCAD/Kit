from json import loads as DecodeJson
from os import environ as ProcessEnv
from pathlib import Path as FilePath
from subprocess import run as RunProcess
from sys import executable as PythonExec

from tests.Research.Inference.Scope.FeatureCatalogueTests import KCatalogue


# the public decoder and saved run command must retain retryable progress when project credentials are unavailable
def CheckStatusFlow(TmpPath: FilePath) -> None:
    RootPath = FilePath(__file__).resolve().parents[3]
    RunPath = TmpPath / "DecoderRun"
    MissingToken = TmpPath / "MissingCredential"
    Environment = {
        **ProcessEnv,
        "KIT_PROJECT_SYNC": "1",
        "KIT_PROJECT_TOKEN_FILE": str(MissingToken),
        "KIT_TEST_NATIVE_GUARD": str(TmpPath / "UntrustedMarker.txt"),
    }
    Process = RunProcess(
        [
            PythonExec,
            "-B",
            str(RootPath / "tests/Research/Planning/OfflineCatalogue.py"),
            "--directory",
            str(RunPath),
            "--solidworks-catalogue",
            str(KCatalogue),
            "--workers",
            "1",
            "--reserved-memory-mib",
            "0",
            "--max-seconds",
            "35",
        ],
        cwd=RootPath,
        env=Environment,
        capture_output=True,
        text=True,
        check=False,
        timeout=150,
    )
    assert Process.returncode == 2, Process.stderr
    assert "native verification refused" in Process.stdout
    assert not (TmpPath / "UntrustedMarker.txt").exists()
    NativeReport = DecodeJson(
        (RunPath / "NativeVerification-solidworks.json").read_bytes()
    )
    assert NativeReport["status"] == "api_unavailable"
    assert NativeReport["live_batch_verified"] is False
    assert NativeReport["conversion_qualified"] is False
    assert "project sync pending" in Process.stderr
    Pending = DecodeJson((RunPath / "ProjectStatusPending.json").read_bytes())
    PlanValue = DecodeJson((RunPath / "CataloguePlan.json").read_bytes())
    assert Pending["Revision"] == PlanValue["source_revision"]
    assert Pending["Stage"] == "decode"
    assert len(Pending["PlanSha256"]) == 64
    assert "Verification" in {
        ScopeRow["Status"] for ScopeRow in Pending["Scopes"].values()
    }
    assert "Done" not in {ScopeRow["Status"] for ScopeRow in Pending["Scopes"].values()}
    AuditPath = TmpPath / "Observation.json"
    Retry = RunProcess(
        [
            PythonExec,
            "-B",
            str(RootPath / "re/automation/Planning/StatusSync.py"),
            "--run",
            str(RunPath),
            "--audit",
            str(AuditPath),
        ],
        cwd=RootPath,
        env=Environment,
        capture_output=True,
        text=True,
        check=False,
        timeout=30,
    )
    assert Retry.returncode == 0, Retry.stderr
    assert DecodeJson(AuditPath.read_bytes()) == Pending
    assert not (RunPath / "ProjectStatusSync.json").exists()
