import json as JsonTools
import os as OsTools
import subprocess as ProcessTools
import sys as SysTools
from pathlib import Path

import pytest as Pytest

from tests.Policy.QueuedMention.CreateRoutes import CreateRoutes


# each case executes the real protected polling cli after the simulated account queue wait
@Pytest.mark.parametrize(
    "CaseName", ("valid", "edited", "deleted", "handled", "unauthorized")
)
def CheckQueued(TmpPath: Path, CaseName: str) -> None:
    RootPath = Path(__file__).resolve().parents[3]
    Config = JsonTools.loads(
        (RootPath / ".agents/skills/standard-pr-practice/ReviewBot.json").read_text()
    )
    ConfigPath = TmpPath / ".agents/skills/standard-pr-practice/ReviewBot.json"
    ConfigPath.parent.mkdir(parents=True)
    _ = ConfigPath.write_text(JsonTools.dumps(Config))
    _ = (TmpPath / "Routes.json").write_text(
        JsonTools.dumps(CreateRoutes(CaseName, Config["AccountReview"]))
    )
    _ = (TmpPath / "Event.json").write_text(
        JsonTools.dumps({"inputs": {"comment": "27"}})
    )
    CommandPath = TmpPath / "gh"
    _ = CommandPath.write_text(
        "#!"
        + SysTools.executable
        + "\n"
        + (Path(__file__).with_name("ApiFixture.py")).read_text()
    )
    CommandPath.chmod(0o700)
    Result = ProcessTools.run(
        [SysTools.executable, str(RootPath / ".github/scripts/Review/PollMentions.py")],
        cwd=TmpPath,
        env={
            **OsTools.environ,
            "PATH": str(TmpPath) + OsTools.pathsep + OsTools.defpath,
            "GITHUB_REPOSITORY": "TryUniCAD/Kit",
            "GITHUB_EVENT_NAME": "workflow_dispatch",
            "GITHUB_EVENT_PATH": str(TmpPath / "Event.json"),
            "GITHUB_OUTPUT": str(TmpPath / "Output.txt"),
            "GH_TOKEN": "",
            "GITHUB_TOKEN": "",
        },
        capture_output=True,
        text=True,
        timeout=20,
    )
    assert (Result.returncode == 0) == (CaseName == "valid"), Result.stderr
    assert (TmpPath / "ReviewRequest/Event.json").exists() == (CaseName == "valid")
    if CaseName == "valid":
        assert (TmpPath / "Output.txt").read_text() == "mention=true\n"
        assert (
            JsonTools.loads((TmpPath / "ReviewRequest/Event.json").read_text())[
                "comment"
            ]["id"]
            == 27
        )
    else:
        assert not (TmpPath / "Output.txt").exists()
    assert not (TmpPath / "ReviewInput").exists()
