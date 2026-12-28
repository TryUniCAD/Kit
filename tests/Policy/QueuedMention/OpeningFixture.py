import json as JsonTools
import os as OsTools
import sys as SysTools
from pathlib import Path

from tests.Policy.QueuedMention.StageOpening import StageOpening


# the real collector must read the opening diff without checking out proposed policy or using network access
def OpeningFixture(WorkPath: Path) -> dict[str, str]:
    RootPath = Path(__file__).resolve().parents[3]
    ConfigName = ".agents/skills/standard-pr-practice/ReviewBot.json"
    Registry = WorkPath / ConfigName
    Registry.parent.mkdir(parents=True)
    _ = Registry.write_bytes((RootPath / ConfigName).read_bytes())
    Client = WorkPath / "gh"
    _ = Client.write_text(
        "#!"
        + SysTools.executable
        + "\n"
        + Path(__file__).with_name("ApiFixture.py").read_text()
    )
    Client.chmod(0o700)
    Settings = {
        **OsTools.environ,
        "PATH": str(WorkPath) + OsTools.pathsep + OsTools.environ["PATH"],
        "PYTHONPATH": str(RootPath / ".github/scripts/Review"),
        "GITHUB_REPOSITORY": "example/repository",
        "GITHUB_EVENT_NAME": "workflow_dispatch",
        "GITHUB_ACTOR_ID": "41898282",
        "GITHUB_EVENT_PATH": str(WorkPath / "Event.json"),
        "GITHUB_OUTPUT": str(WorkPath / "Output.txt"),
        "GITHUB_RUN_ATTEMPT": "1",
        "GITHUB_REF": "refs/heads/main",
        "GIT_CONFIG_GLOBAL": OsTools.devnull,
        "GIT_CONFIG_NOSYSTEM": "1",
        "GIT_ALLOW_PROTOCOL": "file",
        "GH_TOKEN": "",
        "GITHUB_TOKEN": "",
    }

    BaseSha, HeadSha = StageOpening(WorkPath, Settings)
    Settings["GITHUB_SHA"] = BaseSha
    Repository = {"full_name": "example/repository", "id": 1, "default_branch": "main"}
    PullData = {
        "state": "open",
        "number": 611,
        "id": 88,
        "user": {"id": 17},
        "created_at": "2026-12-24T12:00:00Z",
        "changed_files": 1,
        "title": "Update merge authorization",
        "body": None,
        "head": {
            "sha": HeadSha,
            "repo": {"id": 2, "full_name": "contributor/repository"},
        },
        "base": {"ref": "main", "repo": Repository, "sha": BaseSha},
    }
    _ = (WorkPath / "Opening.json").write_text(
        JsonTools.dumps(
            {
                "action": "opened",
                "repository": Repository,
                "number": 611,
                "pull_request": PullData,
            }
        )
    )
    _ = (WorkPath / "Routes.json").write_text(
        JsonTools.dumps(
            {
                "repos/example/repository/pulls/611": PullData,
                "repos/example/repository/git/ref/heads/main": {
                    "object": {"sha": BaseSha}
                },
                f"repos/example/repository/compare/{BaseSha}...{HeadSha}": {
                    "merge_base_commit": {"sha": BaseSha}
                },
                f"repos/example/repository/commits/{HeadSha}/check-runs": {
                    "check_runs": []
                },
            }
        )
    )
    return Settings
