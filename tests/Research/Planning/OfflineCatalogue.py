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


# the isolated process must bind the native boundary before loading the catalogue runner
def MainRun() -> None:
    RootPath = FilePath(__file__).resolve().parents[3]
    SearchPath.insert(0, str(RootPath / "re/automation"))
    VerifyBatch = CastValue(
        VerifierModule, ImportModule("NativeAcceptance.VerifyBatch")
    )
    VerifyBatch.ApiStatus = RefuseNative
    VerifyBatch.RunCase = BlockCase
    if Arguments[1:] == ["--guard-probe"]:
        assert VerifyBatch.ApiStatus("solidworks")["status"] == "unavailable"
        assert VerifyBatch.RunCase is BlockCase
        try:
            _ = BlockCase("solidworks", RootPath, RootPath, "control", {})
        except RuntimeError as Error:
            assert str(Error) == "native case forbidden by offline fixture"
        else:
            raise RuntimeError("native dispatch guard failed")
        return
    Arguments[0] = str(RootPath / "re/automation/InferenceGrid/RunFeatureCatalogue.py")
    _ = RunPath(Arguments[0], run_name="__main__")


if __name__ == "__main__":
    MainRun()
