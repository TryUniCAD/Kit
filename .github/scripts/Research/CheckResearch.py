import subprocess as Subprocess
import sys as SystemArgs
from pathlib import Path as FilePath

from CheckArtifact import CheckArtifact


# research validation must inspect candidate syntax without importing or executing changed tools
def CheckResearch():
    BaseSha = SystemArgs.argv[1]
    if len(BaseSha) != 40 or any(Value not in "0123456789abcdef" for Value in BaseSha):
        raise ValueError("Expected an exact research base revision")
    Result = Subprocess.run(
        ["git", "diff", "--name-only", "--diff-filter=ACMRT", "-z", BaseSha, "HEAD"],
        check=True,
        capture_output=True,
    )
    for RawName in Result.stdout.split(b"\0"):
        if not RawName:
            continue
        CheckArtifact(FilePath(RawName.decode("utf-8")))
        print(RawName.decode("utf-8"))


if __name__ == "__main__":
    CheckResearch()
