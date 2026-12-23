from pathlib import Path as FilePath
from subprocess import run as RunProcess


# detached disposable commits exercise real diff inspection without creating or changing any task branch
def SeedResearch(TempRoot: FilePath) -> tuple[list[str], str]:
    GitArgs = [
        "git",
        "-C",
        str(TempRoot),
        "-c",
        "user.name=fixture",
        "-c",
        "user.email=fixture@example.invalid",
        "-c",
        "commit.gpgsign=false",
    ]
    _ = RunProcess([*GitArgs, "init", "-q"], check=True, capture_output=True)
    TreeSha = RunProcess(
        [*GitArgs, "write-tree"], check=True, capture_output=True, text=True
    ).stdout.strip()
    BaseSha = RunProcess(
        [*GitArgs, "commit-tree", TreeSha, "-m", "base"],
        check=True,
        capture_output=True,
        text=True,
    ).stdout.strip()
    _ = RunProcess(
        [*GitArgs, "checkout", "--detach", BaseSha], check=True, capture_output=True
    )
    return GitArgs, BaseSha
