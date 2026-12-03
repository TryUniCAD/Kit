from json import dumps as EncodeJson, loads as DecodeJson
from pathlib import Path as FilePath
from subprocess import PIPE as PipeFile, Popen as StartProcess

from pytest import mark as TestMark

from tests.CliResearch.ReaderSession.CauseDrift import CauseDrift
from tests.CliResearch.ReaderSession.PrivateRoot import PrivateRoot
from tests.CliResearch.ReaderSession.ReadFrame import ReadFrame
from tests.CliResearch.ReaderSession.ReaderArgs import ReaderArgs
from tests.CliResearch.ResearchAssets import KSwAsset


# changes behind the ready frame must stop the process before it publishes stale evidence
@TestMark.parametrize("Identity", ("sdk", "data", "tool", "head"))
def CheckDrift(TmpPath: FilePath, Identity: str) -> None:
    Checkout = PrivateRoot(TmpPath)
    Output = TmpPath / "Decoded"
    Frames = TmpPath / "Frames.jsonl"
    Request = EncodeJson(
        {"id": "drift", "asset_paths": [KSwAsset], "output": str(Output)}
    )
    with (
        Frames.open("wb") as Capture,
        StartProcess(
            ReaderArgs(Checkout, "--session"),
            cwd=TmpPath,
            stdin=PipeFile,
            stdout=Capture,
            stderr=PipeFile,
            text=True,
        ) as Reader,
    ):
        try:
            Ready = ReadFrame(Frames)
            assert Ready["status"] == "ready"
            CauseDrift(Checkout, Identity)
            _, Errors = Reader.communicate(Request + "\n", timeout=90)
            assert Reader.returncode == 1, Errors
        finally:
            if Reader.poll() is None:
                if Reader.stdin is not None:
                    Reader.stdin.close()
                Reader.kill()
                _ = Reader.wait(timeout=30)
    ReadyText, ErrorText = Frames.read_text(encoding="utf-8").splitlines()
    assert DecodeJson(ReadyText) == Ready
    Error = DecodeJson(ErrorText)
    assert Error["pid"] == Ready["pid"] and Error["reader_initializations"] == 1
    assert Error["id"] == "drift" and Error["status"] == "error"
    assert (
        Error["fatal"] is True and "restart against a stable checkout" in Error["error"]
    )
    assert not Output.exists()
    assert not list(TmpPath.glob(".reader-*"))
