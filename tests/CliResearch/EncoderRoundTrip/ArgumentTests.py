from pathlib import Path as FilePath
from subprocess import CompletedProcess

from pytest import mark as TestMark

from tests.CliResearch.EncoderRoundTrip.RunEncoder import RunEncoder
from tests.CliResearch.ResearchClient import ResearchCli


# invalid driving values must fail before publishing any research scope or candidate
@TestMark.parametrize("DepthValue", ("0", "-1", "nan", "inf"))
def CheckBadDepth(TmpPath: FilePath, DepthValue: str) -> None:
    SourcePath = TmpPath / "Invalid.SLDPRT"
    _ = SourcePath.write_bytes(b"invalid native input")
    OutputPath = TmpPath / "Rejected"
    Result = RunEncoder(TmpPath, "solidworks", SourcePath, OutputPath, DepthValue)
    assert Result.returncode == 1, Result.stderr
    assert not OutputPath.exists()
    assert not list(TmpPath.glob(".encoder-round-trip-*"))


# command argument refusals must cross the installed launcher and reach the candidate checkout
def RunBatchCli(TmpPath: FilePath, *Arguments: str) -> CompletedProcess[str]:
    return ResearchCli(
        TmpPath,
        "encoder-round-trip",
        "solidworks-batch",
        "--source",
        str(TmpPath / "Candidate.SLDPRT"),
        "--output",
        str(TmpPath / "RejectedBatch"),
        "--template",
        str(TmpPath / "Part.prtdot"),
        *Arguments,
    )


# supported schedule and cache choices must reach pool validation before any native admission
@TestMark.parametrize(
    "ScheduleArgs",
    (
        (),
        ("--preparation-schedule", "wave", "--source-cache", "on"),
        ("--preparation-schedule", "wave", "--source-cache", "off"),
        ("--preparation-schedule", "streamed", "--source-cache", "on"),
        ("--preparation-schedule", "streamed", "--source-cache", "off"),
    ),
    ids=(
        "defaults",
        "wave-cache-on",
        "wave-cache-off",
        "streamed-cache-on",
        "streamed-cache-off",
    ),
)
def CheckPoolLimit(TmpPath: FilePath, ScheduleArgs: tuple[str, ...]) -> None:
    Result = RunBatchCli(
        TmpPath, "--depth-mm", "2.37", "--workers", "33", *ScheduleArgs
    )
    assert Result.returncode == 1, Result.stderr
    assert "workers" in Result.stderr and "attempts" in Result.stderr
    assert not (TmpPath / "RejectedBatch").exists()


# invalid choices must fail in the research parser before the desktop or output is touched
@TestMark.parametrize("OptionName", ("--preparation-schedule", "--source-cache"))
def CheckBatchMode(TmpPath: FilePath, OptionName: str) -> None:
    Result = RunBatchCli(TmpPath, "--depth-mm", "2.37", OptionName, "invalid")
    assert Result.returncode == 2, Result.stderr
    assert OptionName in Result.stderr and "invalid choice" in Result.stderr
    assert not (TmpPath / "RejectedBatch").exists()


# builder limits must be validated before opening inputs or admitting any native work
@TestMark.parametrize("BuilderLimit", ("0", "33"))
def CheckBuildLimit(TmpPath: FilePath, BuilderLimit: str) -> None:
    Result = RunBatchCli(
        TmpPath, "--depth-mm", "2.37", "--builder-workers", BuilderLimit
    )
    assert Result.returncode == 1, Result.stderr
    assert "--builder-workers" in Result.stderr and "between 1 and 32" in Result.stderr
    assert not (TmpPath / "RejectedBatch").exists()


# a valid builder ceiling may exceed the global native limit because admission caps it
def CheckBuildCap(TmpPath: FilePath) -> None:
    Result = RunBatchCli(
        TmpPath,
        "--depth-mm",
        "2.37",
        "--workers",
        "1",
        "--builder-workers",
        "2",
        "--launch-offset",
        "61",
    )
    assert Result.returncode == 1, Result.stderr
    assert "launch offset" in Result.stderr
    assert not (TmpPath / "RejectedBatch").exists()


# retry selection needs both provenance pins and excludes new depths before native admission
@TestMark.parametrize(
    ("RetryArgs", "Diagnostic"),
    (
        (("--retry-from", "OriginalCampaign"), "must be supplied together"),
        (
            ("--depth-mm", "2.37", "--retry-sha256", "0" * 64),
            "must be supplied together",
        ),
        (
            (
                "--depth-mm",
                "2.37",
                "--retry-from",
                "OriginalCampaign",
                "--retry-sha256",
                "0" * 64,
            ),
            "not allowed with argument",
        ),
    ),
    ids=("missing-hash", "missing-campaign", "conflicting-depth"),
)
def CheckBatchRetry(
    TmpPath: FilePath, RetryArgs: tuple[str, ...], Diagnostic: str
) -> None:
    Result = RunBatchCli(TmpPath, *RetryArgs)
    assert Result.returncode == 2, Result.stderr
    assert "--retry-from" in Result.stderr and Diagnostic in Result.stderr
    assert not (TmpPath / "RejectedBatch").exists()
