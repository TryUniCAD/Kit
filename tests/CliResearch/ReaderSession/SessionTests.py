from json import dumps as EncodeJson, loads as DecodeJson
from pathlib import Path as FilePath
from subprocess import run as RunProcess

from tests.CliResearch.ReaderSession.AssertOutput import AssertOutput
from tests.CliResearch.ReaderSession.ReaderArgs import ReaderArgs
from tests.CliResearch.ResearchAssets import KSwAsset
from tests.CliResearch.ResearchRoot import ReadHead, ResearchRoot


# recoverable protocol requests must leave the initialized reader and output paths intact
def CheckSession(TmpPath: FilePath) -> None:
    Checkout = ResearchRoot()
    Single = TmpPath / "Single"
    First = TmpPath / "First"
    Later = TmpPath / "Later"
    Occupied = TmpPath / "Occupied"
    Occupied.mkdir()
    Sentinel = Occupied / "Sentinel"
    _ = Sentinel.write_bytes(b"keep occupied output")
    Requests = [
        EncodeJson({"id": "first", "asset_paths": [KSwAsset], "output": str(First)}),
        "{invalid",
        EncodeJson(
            {"id": "occupied", "asset_paths": [KSwAsset], "output": str(Occupied)}
        ),
        EncodeJson({"id": "later", "asset_paths": [KSwAsset], "output": str(Later)}),
    ]
    Result = RunProcess(
        ReaderArgs(Checkout, "--session"),
        input="\n".join(Requests) + "\n",
        cwd=TmpPath,
        capture_output=True,
        text=True,
        timeout=180,
    )
    assert Result.returncode == 0, Result.stderr
    Ready, Accepted, Invalid, Rejected, Recovered = [
        DecodeJson(Frame) for Frame in Result.stdout.splitlines()
    ]
    assert Ready["status"] == "ready" and Ready["protocol"] == 1
    assert Ready["pid"] > 0 and Ready["sdk_revision"] == ReadHead(Checkout)
    for Frame in (Ready, Accepted, Invalid, Rejected, Recovered):
        assert Frame["pid"] == Ready["pid"] and Frame["reader_initializations"] == 1
    assert Invalid["status"] == "error" and Invalid["id"] is None
    assert Rejected["status"] == "error" and Rejected["id"] == "occupied"
    assert "output already exists" in Rejected["error"]
    assert Invalid["fatal"] is Rejected["fatal"] is False
    assert {Value.name for Value in Occupied.iterdir()} == {"Sentinel"}
    assert Sentinel.read_bytes() == b"keep occupied output"
    Baseline = RunProcess(
        ReaderArgs(Checkout, "--asset", KSwAsset, "--output", str(Single)),
        cwd=TmpPath,
        capture_output=True,
        text=True,
        timeout=180,
    )
    assert Baseline.returncode == 0, Baseline.stderr
    for Identity, BatchPath, Frame in (
        ("first", First, Accepted),
        ("later", Later, Recovered),
    ):
        assert Frame["status"] == "ok" and Frame["id"] == Identity
        AssertOutput(BatchPath, Frame["result"], Single)
