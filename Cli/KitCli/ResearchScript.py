import sys as System
from pathlib import Path as FilePath

from convert.Commands.CliOptions import CliOptions
from convert.Commands.ResearchTools import KResearchScripts
from KitCli.CanWindowsStop import CanWindowsStop


# the shared route keeps programme selection and argument forwarding consistent
def IsProgramme(Options: CliOptions) -> bool:
    if Options.Command != "run" or Options.ResearchTool != "solidworks":
        return False
    Names = {Value.partition("=")[0] for Value in Options.ToolArgs}
    if "--programme" in Names:
        return True
    if Names & {
        "--input",
        "--catalogue",
        "--solidworks-catalogue",
        "--fusion-catalogue",
    }:
        return False
    return bool(Names & {"--source", "--template", "--depth-mm"})


# trusted checkout validation keeps research execution inside the selected source tree
def ResearchScript(Options: CliOptions) -> tuple[FilePath, FilePath]:
    if Options.ResearchRoot is None:
        raise ValueError("Research requires --root pointing to a trusted PR94 checkout")
    RootPath = Options.ResearchRoot.expanduser().resolve()
    ScriptName = (
        "InferenceGrid/RunFeatureCatalogue.py"
        if Options.Command == "run"
        else KResearchScripts.get(Options.ResearchTool)
    )
    if IsProgramme(Options):
        ScriptName = "EncoderRoundTrip/Programme.py"
    if ScriptName is None:
        raise ValueError("Unknown research tool")
    ScriptPath = RootPath / "re" / "automation" / ScriptName
    if (
        not (RootPath / ".git").exists()
        or not (RootPath / "src" / "convert").is_dir()
        or not ScriptPath.is_file()
        or (
            Options.ResearchTool == "compare"
            and not ScriptPath.with_name("UnifiedExports.py").is_file()
        )
    ):
        if Options.ResearchTool == "compare":
            raise ValueError(
                "Research compare requires a trusted checkout containing re/automation/CompareDecoded.py and UnifiedExports.py"
            )
        raise ValueError(
            "Selected checkout does not contain the requested PR94 research tool"
        )
    if not ScriptPath.resolve().is_relative_to(RootPath):
        raise ValueError("Research script must remain inside the selected checkout")
    if (
        System.platform == "win32"
        and Options.ResearchTool == "supervisor"
        and not CanWindowsStop(ScriptPath)
    ):
        raise ValueError(
            "Selected supervisor lacks Windows console shutdown protocol 1; "
            + "update the selected --root research checkout before running it"
        )
    return RootPath, ScriptPath
