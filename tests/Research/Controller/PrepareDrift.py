from json import dumps as DumpJson
from pathlib import Path as FilePath
from subprocess import run as RunProcess

from tests.Research.Controller.PrepareFixture import PrepareFixture


# a real commit transition reproduces an operator updating a checkout after saving its programme plan
def PrepareDrift(TmpPath: FilePath) -> tuple[FilePath, FilePath, str]:
    Checkout = PrepareFixture(TmpPath)
    Revision = RunProcess(
        ["git", "-C", str(Checkout), "rev-parse", "HEAD"],
        capture_output=True,
        text=True,
        check=True,
        timeout=30,
    ).stdout.strip()
    RunPath = TmpPath / "Run"
    (RunPath / "Catalogue").mkdir(parents=True)
    PlanText = DumpJson(
        {
            "schema": 1,
            "source_root": str(Checkout.resolve()),
            "source_revision": Revision,
            "chunk_seconds": 1,
            "chunk_cases": 1,
            "work_kind": "catalogue",
            "arguments": [],
            "invocation_directory": str(TmpPath),
        }
    )
    _ = (RunPath / "ProgrammeCataloguePlan.json").write_text(PlanText, encoding="utf-8")
    _ = RunProcess(
        [
            "git",
            "-C",
            str(Checkout),
            "-c",
            "user.name=Catalogue process fixture",
            "-c",
            "user.email=catalogue@example.invalid",
            "-c",
            "commit.gpgsign=false",
            "commit",
            "--allow-empty",
            "-qm",
            "Advance catalogue source fixture",
        ],
        check=True,
        timeout=30,
    )
    return Checkout, RunPath, PlanText
