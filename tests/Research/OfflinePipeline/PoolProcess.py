from collections.abc import Callable as CallValue
from concurrent.futures import Future as TrialFuture
from concurrent.futures.process import BrokenProcessPool as PoolBroken
from importlib import import_module as LoadModule
from types import ModuleType as LoadedModule
from typing import cast as CastValue
from os import kill as StopProcess
from pathlib import Path as FilePath, PureWindowsPath as WinPath
from signal import SIGTERM as TermSignal
from sys import argv as Arguments, version_info as VersionInfo


# the worker contract must reproduce standalone bytes and contain independently detected failures
def CheckProcess(RootPath: FilePath, SourcePath: FilePath, OutPath: FilePath) -> None:
    Pipeline = LoadModule("EncoderRoundTrip.Pipeline")
    PoolModule = LoadModule("EncoderRoundTrip.CampaignOfflinePool")
    SourceModule = LoadModule("EncoderRoundTrip.Source")
    SourceBytes = SourcePath.read_bytes()
    _, NeutralBytes, HasArchive = SourceModule.decode_document(
        SourceBytes, "solidworks.sldprt"
    )
    NeutralPath = OutPath / "WriterSource.json"
    _ = NeutralPath.write_bytes(NeutralBytes)
    Snapshot = {
        "path": NeutralPath,
        "checkout": Pipeline._checkout_identity(RootPath, "EncoderRoundTrip.Solidworks"),
        "source_sha256": Pipeline.digest(SourceBytes),
        "neutral_sha256": Pipeline.digest(NeutralBytes),
        "comparison_only_archive": HasArchive,
    }
    FirstPath = OutPath / "TrialOne" / "Writer"
    LastPath = OutPath / "TrialTwo" / "Writer"
    with PoolModule.CampaignOfflinePool(
        RootPath, SourcePath, Snapshot, writer_workers=1, replay_workers=1
    ) as Pool:
        First = Pool.submit_writer(RootPath, SourcePath, FirstPath, 12.19).result(45)
        Pool.check_epoch()
        Last = Pool.submit_writer(RootPath, SourcePath, LastPath, 13.41).result(45)
        WorkerPid = First["offline_worker"]["pid"]
        assert WorkerPid == Last["offline_worker"]["pid"]
        DirectPath = OutPath / "Standalone"
        Direct = Pipeline.run_round_trip(
            RootPath,
            SourcePath,
            DirectPath,
            "solidworks",
            {"dimension": "depth", "value_mm": 12.19},
            native_locator_directory=str(
                WinPath(First["native_locators"]["edited"]).parent
            ),
        )
        assert Direct["candidate_sha256"] == First["candidate_sha256"]
        assert First["candidate_sha256"]["edited"] != Last["candidate_sha256"]["edited"]
        for RoleName in Pipeline.ROLES:
            PartName = RoleName + ".SLDPRT"
            assert (DirectPath / PartName).read_bytes() == (
                FirstPath / PartName
            ).read_bytes()
        if VersionInfo >= (3, 14):
            CheckReplay(Pool.replay, FirstPath, LastPath, WorkerPid)
        CheckCrash(
            Pool.submit_writer, Pool.check_epoch, RootPath, SourcePath, OutPath, WorkerPid
        )
    CheckWire(PoolModule, RootPath, SourcePath, OutPath, Snapshot)
    CheckEpoch(PoolModule, RootPath, SourcePath, NeutralPath, Snapshot)


# a corrupted candidate must fail before reading native receipts and leave a reusable replay process
def CheckReplay(
    ReplayCase: CallValue[[FilePath], dict[str, object] | None],
    FirstPath: FilePath,
    LastPath: FilePath,
    WorkerPid: int,
) -> None:
    CandidatePath = FirstPath / "edited.SLDPRT"
    _ = CandidatePath.write_bytes(b"corrupted candidate")
    FirstResult = ReplayCase(FirstPath.parent)
    LastResult = ReplayCase(LastPath.parent)
    assert FirstResult is not None and LastResult is not None
    assert FirstResult["pid"] == LastResult["pid"] != WorkerPid
    assert FirstResult["status"] == LastResult["status"] == "failed"
    Errors = CastValue(list[dict[str, str]], FirstResult["errors"])
    assert Errors == [
        {
            "type": "ValueError",
            "message": "edited.SLDPRT bytes do not match the round-trip manifest",
        }
    ]
    assert not (FirstPath / "edited-receipt.json").exists()


# killing the actual writer process must invalidate any remaining publication attempts
def CheckCrash(
    SubmitTrial: CallValue[[FilePath, FilePath, FilePath, float], TrialFuture[object]],
    CheckFence: CallValue[[], None],
    RootPath: FilePath,
    SourcePath: FilePath,
    OutPath: FilePath,
    WorkerPid: int,
) -> None:
    StopProcess(WorkerPid, TermSignal)
    try:
        SubmitTrial(RootPath, SourcePath, OutPath / "Crash", 14.19).result(20)
    except PoolBroken:
        pass
    else:
        raise AssertionError("exited writer accepted a new trial")
    try:
        CheckFence()
    except RuntimeError as Problem:
        assert "invalid" in str(Problem)
    else:
        raise AssertionError("failed writer allowed campaign publication")


# the real child transport must carry an invalid writer frame without hanging its caller
def BadReply(*Ignored: object) -> dict[str, object]:
    return {"status": "awaiting_native"}


# an invalid frame from a normally exited task invalidates the campaign without publishing
def CheckWire(
    PoolModule: LoadedModule,
    RootPath: FilePath,
    SourcePath: FilePath,
    OutPath: FilePath,
    Snapshot: dict[str, object],
) -> None:
    WriterTask = PoolModule._write_trial
    PoolModule._write_trial = BadReply
    try:
        with PoolModule.CampaignOfflinePool(
            RootPath, SourcePath, Snapshot, writer_workers=1, replay_workers=1
        ) as Pool:
            try:
                Pool.submit_writer(
                    RootPath, SourcePath, OutPath / "Malformed", 14.19
                ).result(20)
            except ValueError as Problem:
                assert "process identity" in str(Problem)
            else:
                raise AssertionError("malformed writer reply reached the caller")
            try:
                with Pool.publication_guard():
                    raise AssertionError("malformed writer reply allowed publication")
            except RuntimeError as Problem:
                assert "invalid" in str(Problem)
    finally:
        PoolModule._write_trial = WriterTask


# the actual publication guard must refuse mutation of the checked source snapshot
def CheckEpoch(
    PoolModule: LoadedModule,
    RootPath: FilePath,
    SourcePath: FilePath,
    NeutralPath: FilePath,
    Snapshot: dict[str, object],
) -> None:
    with PoolModule.CampaignOfflinePool(
        RootPath, SourcePath, Snapshot, writer_workers=1, replay_workers=1
    ) as Pool:
        _ = NeutralPath.write_bytes(b"changed")
        try:
            with Pool.publication_guard():
                raise AssertionError("changed neutral snapshot reached publication")
        except ValueError as Problem:
            assert "changed" in str(Problem)


if __name__ == "__main__":
    RootArg, SourceArg, OutputArg = (FilePath(Value) for Value in Arguments[1:])
    CheckProcess(RootArg, SourceArg, OutputArg)
