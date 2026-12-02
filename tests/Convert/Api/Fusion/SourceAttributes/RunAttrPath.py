from pathlib import Path as FilePath
from subprocess import CompletedProcess, run as RunProcess
from sys import executable as KPythonPath


# separate command processes ensure a shared writer guard protects both public entry points
def RunAttrPath(
    EntryName: str, Source: FilePath, Target: FilePath, FormatId: str
) -> CompletedProcess[str]:
    Arguments: tuple[str, ...]
    if EntryName == "sdk":
        Arguments = (
            "tests.Convert.Api.Fusion.SourceAttributes.RunAttrSdk",
            str(Source),
            str(Target),
            FormatId,
        )
        Directory = FilePath(__file__).resolve().parents[5]
    else:
        Arguments = (
            EntryName,
            "convert",
            str(Source),
            str(Target),
            "--from",
            "interchange.json",
            "--to",
            FormatId,
            "--overwrite",
            "--json",
        )
        Directory = Source.parent
    return RunProcess(
        (KPythonPath, "-m", *Arguments),
        cwd=Directory,
        check=False,
        capture_output=True,
        text=True,
        timeout=90,
    )
