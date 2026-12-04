from json import loads as ParseJson
from pathlib import Path as FilePath

from pytest import MonkeyPatch as PatchScope

from tests.Research.Controller.CatalogueChunkProcess import CompleteClaim, SelectChunk
from tests.Research.ControllerPoolTests import ClaimName, PoolJob, WriteJobs
from tests.Research.JobClient import JobClient


# a shared native capture and its decodes must use two places while later work remains claimable next chunk
def CheckCaseLimit(TmpPath: FilePath, MonkeyPatch: PatchScope) -> None:
    Client = JobClient(TmpPath)
    JobList = [
        PoolJob("capture-ab", "fixture.capture"),
        PoolJob("capture-c", "fixture.capture"),
        PoolJob("decode-a", "fixture.decode", depends_on=["capture-ab"]),
        PoolJob("decode-b", "fixture.decode", depends_on=["capture-ab"]),
        PoolJob("decode-c", "fixture.decode", depends_on=["capture-c"]),
    ]
    _ = Client.RunCli("submit-batch", str(WriteJobs(TmpPath, JobList)))
    _ = Client.RunCli("pool", "native", "--kind", "fixture.capture")
    _ = Client.RunCli("pool", "decode", "--kind", "fixture.decode")

    SelectChunk(Client, TmpPath / "First.json", MonkeyPatch, ["case-a", "case-b"])
    CompleteClaim(Client, TmpPath, "native", "capture-ab")
    assert ClaimName(Client, TmpPath / "NativeLimit.json", "--pool", "native") is None
    CompleteClaim(Client, TmpPath, "decode", "decode-a")
    CompleteClaim(Client, TmpPath, "decode", "decode-b")
    assert ClaimName(Client, TmpPath / "DecodeLimit.json", "--pool", "decode") is None
    Status = ParseJson(Client.RunCli("status", "--job", "capture-c"))
    assert Status["jobs"][0]["state"] == "queued"

    SelectChunk(Client, TmpPath / "Second.json", MonkeyPatch, ["case-c"])
    CompleteClaim(Client, TmpPath, "native", "capture-c")
    CompleteClaim(Client, TmpPath, "decode", "decode-c")
