import subprocess as ProcessTools
from pathlib import Path
from typing import cast as CastValue


# the reviewer must return the exact seeded source blob before generated receipts can count
def VerifyPlanInput(
    Initial: dict[str, object],
    CaseName: str,
    WorkPath: Path,
    BeforeSha: str,
    EnvState: dict[str, str],
) -> None:
    Sources = CastValue(list[dict[str, object]], Initial["files"])
    Source = next(
        Source
        for Source in Sources
        if Source["path"] == "Documentation/Planning/Links.json"
    )
    if CaseName == "oversize":
        assert Initial["input_complete"] is False
        assert Source["omitted"] == (
            "Changed content requires a separate binary or large file review"
        )
        assert not any("verified_generated" in Source for Source in Sources)
        return
    assert Initial["input_complete"] is True
    Before = ProcessTools.run(
        ["git", "show", f"{BeforeSha}:Documentation/Planning/Links.json"],
        cwd=WorkPath,
        env=EnvState,
        capture_output=True,
        check=True,
    ).stdout
    assert Source["before"] == Before.decode("utf-8")
