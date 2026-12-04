from pathlib import Path as FilePath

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


# rejecting invalid pool sizes before admission must leave the native desktop and output untouched
def CheckDesktopWorkerLimit(TmpPath: FilePath) -> None:
    OutputPath = TmpPath / "RejectedBatch"
    Result = ResearchCli(
        TmpPath,
        "encoder-round-trip",
        "solidworks-batch",
        "--source",
        str(TmpPath / "Candidate.SLDPRT"),
        "--output",
        str(OutputPath),
        "--template",
        str(TmpPath / "Part.prtdot"),
        "--depth-mm",
        "2.37",
        "--workers",
        "7",
    )
    assert Result.returncode == 1, Result.stderr
    assert "workers" in Result.stderr and "attempts" in Result.stderr
    assert not OutputPath.exists()
