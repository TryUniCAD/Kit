from json import loads as DecodeJson
from pathlib import Path as FilePath
from subprocess import run as RunProcess

from tests.CliResearch.ReaderSession.ReaderArgs import ReaderArgs
from tests.CliResearch.ResearchRoot import ResearchRoot


# an oversized frame must have a bounded fatal response rather than leaking trailing bytes into a request
def CheckLineLimit(TmpPath: FilePath) -> None:
    Result = RunProcess(
        ReaderArgs(ResearchRoot(), "--session"),
        input=b" " * (8 * 1024 * 1024 + 1),
        cwd=TmpPath,
        capture_output=True,
        timeout=120,
    )
    assert Result.returncode == 1, Result.stderr
    Ready, Error = [DecodeJson(Frame) for Frame in Result.stdout.splitlines()]
    assert Ready["status"] == "ready" and Error["pid"] == Ready["pid"]
    assert Error["id"] is None and Error["status"] == "error"
    assert Error["fatal"] is True and "request exceeds 8 MiB" in Error["error"]
