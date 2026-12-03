from json import dumps as EncodeJson, loads as DecodeJson
from pathlib import Path as FilePath
from subprocess import run as RunProcess

from tests.CliResearch.ReaderSession.ReaderArgs import ReaderArgs
from tests.CliResearch.ResearchAssets import KSwAsset
from tests.CliResearch.ResearchRoot import ResearchRoot


# an outside worker request must fail without damaging the owned reader or writing external results
def CheckScopeFence(TmpPath: FilePath) -> None:
    Checkout = ResearchRoot()
    ScopePath = TmpPath / "Sessions"
    ScopePath.mkdir()
    Outside = TmpPath / "Outside"
    Outside.mkdir()
    Requests = (
        {"id": "outside", "inference_session": str(Outside)},
        {"id": "valid", "asset_paths": [KSwAsset], "output": str(TmpPath / "Decoded")},
    )
    Result = RunProcess(
        ReaderArgs(Checkout, "--session", "--inference-root", str(ScopePath)),
        input="\n".join(EncodeJson(Value) for Value in Requests) + "\n",
        cwd=TmpPath,
        capture_output=True,
        text=True,
        check=False,
        timeout=180,
    )
    assert Result.returncode == 0, Result.stderr
    Ready, Rejected, Accepted = [
        DecodeJson(Frame) for Frame in Result.stdout.splitlines()
    ]
    assert Rejected["status"] == "error" and Rejected["fatal"] is False
    assert Accepted["status"] == "ok"
    assert Ready["pid"] == Rejected["pid"] == Accepted["pid"]
    assert not (Outside / "result.json").exists()
