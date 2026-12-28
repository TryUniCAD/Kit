import subprocess as ProcessTools
import sys as SysTools
from pathlib import Path


# every protected stage must run in a fresh process against the same recorded github responses
def RunReviewStage(Settings: dict[str, str], *Arguments: str) -> str:
    Output = Path(Settings["GITHUB_OUTPUT"])
    _ = Output.write_text("")
    Result = ProcessTools.run(
        [SysTools.executable, *Arguments],
        cwd=Output.parent,
        env=Settings,
        text=True,
        capture_output=True,
        timeout=30,
    )
    assert Result.returncode == 0, Result.stderr
    return Output.read_text()
