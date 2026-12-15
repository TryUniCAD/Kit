from pathlib import Path as FilePath
from subprocess import run as RunProcess


# the trusted transition must reject changed provenance across independent node processes
def CheckTransition() -> None:
    RootPath = FilePath(__file__).resolve().parents[3]
    Result = RunProcess(
        ["node", str(RootPath / "tests/Policy/ResearchCi/TransitionDriver.cjs")],
        capture_output=True,
        text=True,
        timeout=120,
        check=False,
    )
    assert Result.returncode == 0, (Result.stdout, Result.stderr)
    assert "exact: accepted" in Result.stdout
    assert "final default mutation: rejected" in Result.stdout
    assert "filesystem fixture argument: rejected" in Result.stdout
