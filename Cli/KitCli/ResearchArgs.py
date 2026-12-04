from pathlib import Path as FilePath

from convert.Commands.CliOptions import CliOptions
from KitCli.DetectVerify import CanNativeVerify
from KitCli.ResearchScript import IsProgramme


# reader capability detection preserves legacy artifacts while requiring explicit verification status
def ResearchArgs(
    Options: CliOptions, RootPath: FilePath, ScriptPath: FilePath
) -> tuple[list[str], bool]:
    Arguments = list(Options.ToolArgs)
    LegacyReader = False
    if Options.Offline:
        if Options.ResearchTool not in ("solidworks", "fusion"):
            raise ValueError("--offline requires a solidworks or fusion reader")
        if any(
            Value.startswith("--n")
            and "--native-verify".startswith(Value.split("=", 1)[0])
            for Value in Arguments
        ):
            raise ValueError("--offline cannot request native verification")
    if Options.Command == "run" and not IsProgramme(Options):
        Arguments = [*Arguments, "--batch-format", Options.ResearchTool]
    elif Options.ResearchTool == "compare":
        Arguments = ["--unified", *Arguments]
    elif Options.ResearchTool in (
        "solidworks",
        "fusion",
        "corpus",
        "encoder-round-trip",
    ):
        if any(
            Value.split("=", 1)[0] in ("--r", "--ro", "--roo", "--root")
            for Value in Arguments
        ):
            raise ValueError("Set research --root once, before the tool name")
        Arguments = ["--root", str(RootPath), *Arguments]
        if Options.Command != "run" and Options.ResearchTool in (
            "solidworks",
            "fusion",
        ):
            if (
                not Options.Offline
                and "--help" not in Arguments
                and "-h" not in Arguments
            ):
                if CanNativeVerify(ScriptPath):
                    Arguments.append("--native-verify")
                else:
                    LegacyReader = True
    return Arguments, LegacyReader
