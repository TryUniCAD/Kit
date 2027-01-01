import subprocess as ProcessTools
from pathlib import Path


# isolated fixture revisions retain exact generated trees without changing repository refs
def CommitPlanTree(TempPath: Path, EnvState: dict[str, str], Revision: str) -> str:
    TreeName = ProcessTools.run(
        ["git", "write-tree"],
        cwd=TempPath,
        env=EnvState,
        capture_output=True,
        text=True,
        check=True,
    ).stdout.strip()
    return ProcessTools.run(
        ["git", "commit-tree", TreeName, "-p", Revision],
        input="coverage process\n",
        cwd=TempPath,
        env=EnvState,
        capture_output=True,
        text=True,
        check=True,
    ).stdout.strip()
