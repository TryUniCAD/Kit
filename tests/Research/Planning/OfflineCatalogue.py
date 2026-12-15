from collections.abc import Callable
from importlib import import_module as ImportModule
from os import environ as ProcessEnv
from pathlib import Path as FilePath
from runpy import run_path as RunPath
from sys import argv as Arguments
from sys import path as SearchPath
from typing import Protocol
from typing import cast as CastValue


# the fixture changes only the verifier availability and case dispatch boundaries
class VerifierModule(Protocol):
    ApiStatus: Callable[[str], dict[str, str]]
    RunCase: Callable[[str, FilePath, FilePath, str, dict[str, object], object], object]
    VerifyBatch: Callable[[FilePath, str, list[object], FilePath], dict[str, object]]


# remote verification must be refused before the verifier considers local availability
class RemoteModule(Protocol):
    RemoteBatch: Callable[[FilePath, str, list[object], FilePath], None]


# the fusion setup boundary must remain unavailable to the offline fixture
class SetupModule(Protocol):
    SetupFusion: Callable[[FilePath], None]


# a missing remote provider keeps verification local without contacting a configured host
def RefuseRemote(
    RootPath: FilePath, Application: str, Samples: list[object], OutputPath: FilePath
) -> None:
    _ = RootPath, Application, Samples, OutputPath


# automatic application setup is never permitted in this offline fixture
def BlockSetup(RootPath: FilePath) -> None:
    _ = RootPath
    raise RuntimeError("native setup forbidden by offline fixture")


# this fixture reports the native provider unavailable while preserving the verifier report path
def RefuseNative(Application: str) -> dict[str, str]:
    _ = Application
    _ = FilePath(ProcessEnv["KIT_TEST_NATIVE_GUARD"]).write_text(
        "native verification refused", encoding="utf-8"
    )
    return {"status": "unavailable", "action": "fixture forbids native verification"}


# a second guard fails closed if the verifier attempts a native case despite unavailable status
def BlockCase(
    Application: str,
    WorkPath: FilePath,
    SourcePath: FilePath,
    CaseRole: str,
    Availability: dict[str, object],
    Configuration: object = None,
) -> object:
    _ = Application, WorkPath, SourcePath, CaseRole, Availability, Configuration
    raise RuntimeError("native case forbidden by offline fixture")


# the guard probe checks all refusal points before any catalogue process is started
def CheckGuard(
    RootPath: FilePath,
    VerifyBatch: VerifierModule,
    RemoteBatch: RemoteModule,
    SetupFusion: SetupModule,
) -> None:
    assert VerifyBatch.ApiStatus("solidworks")["status"] == "unavailable"
    assert VerifyBatch.RunCase is BlockCase
    assert RemoteBatch.RemoteBatch is RefuseRemote
    assert SetupFusion.SetupFusion is BlockSetup
    RefuseRemote(RootPath, "solidworks", [], RootPath)
    ReportPath = FilePath(ProcessEnv["KIT_TEST_NATIVE_GUARD"]).with_suffix(".json")
    Report = VerifyBatch.VerifyBatch(RootPath, "solidworks", [], ReportPath)
    assert Report["status"] == "api_unavailable"
    assert Report["live_batch_verified"] is False
    try:
        BlockSetup(RootPath)
    except RuntimeError as Error:
        assert str(Error) == "native setup forbidden by offline fixture"
    else:
        raise RuntimeError("native setup guard failed")
    try:
        _ = BlockCase("solidworks", RootPath, RootPath, "control", {})
    except RuntimeError as Error:
        assert str(Error) == "native case forbidden by offline fixture"
    else:
        raise RuntimeError("native dispatch guard failed")


# the isolated process must bind the native boundary before loading the catalogue runner
def MainRun() -> None:
    RootPath = FilePath(__file__).resolve().parents[3]
    SearchPath.insert(0, str(RootPath / "re/automation"))
    SearchPath.insert(0, str(RootPath / "src"))
    VerifyBatch = CastValue(
        VerifierModule, ImportModule("NativeAcceptance.VerifyBatch")
    )
    RemoteBatch = CastValue(RemoteModule, ImportModule("NativeAcceptance.RemoteBatch"))
    SetupFusion = CastValue(SetupModule, ImportModule("NativeAcceptance.SetupFusion"))
    RemoteBatch.RemoteBatch = RefuseRemote
    SetupFusion.SetupFusion = BlockSetup
    VerifyBatch.ApiStatus = RefuseNative
    VerifyBatch.RunCase = BlockCase
    if Arguments[1:] == ["--guard-probe"]:
        CheckGuard(RootPath, VerifyBatch, RemoteBatch, SetupFusion)
        return
    Arguments[0] = str(RootPath / "re/automation/InferenceGrid/RunFeatureCatalogue.py")
    _ = RunPath(Arguments[0], run_name="__main__")


if __name__ == "__main__":
    MainRun()
