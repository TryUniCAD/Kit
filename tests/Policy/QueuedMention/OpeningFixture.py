import json as JsonTools
import os as OsTools
import subprocess as ProcessTools
import sys as SysTools
from pathlib import Path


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

    # local origins exercise immutable fetches without giving proposed files access to a hosted runner
    def RunGit(*Arguments: str) -> str:
        return ProcessTools.run(
            ["git", *Arguments],
            cwd=WorkPath,
            env=Settings,
            check=True,
            capture_output=True,
            text=True,
            timeout=15,
        ).stdout.strip()

    _ = RunGit("init", "-q", "--initial-branch=fix/opening-review-fixture")
    _ = RunGit("config", "user.name", "Review fixture")
    _ = RunGit("config", "user.email", "review@example.invalid")
    _ = RunGit("remote", "add", "origin", ".")
    for FileName in (
        "AGENTS.md",
        "Roadmap.md",
        ".agents/skills/standard-pr-practice/SKILL.md",
        "Documentation/Planning/Generated/Tasks.md",
        "Documentation/Planning/Generated/Deliveries.md",
        "Documentation/Reference/Operations/CadSuccessCriteria.md",
    ):
        FilePath = WorkPath / FileName
        FilePath.parent.mkdir(parents=True, exist_ok=True)
        _ = FilePath.write_text("Only administrators may authorize merges.\n")
    _ = RunGit("add", "AGENTS.md", "Roadmap.md", ".agents", "Documentation")
    _ = RunGit("commit", "-qm", "base")
    BaseSha = RunGit("rev-parse", "HEAD")
    _ = (WorkPath / "AGENTS.md").write_text(
        "Merge authorization has a separate owner.\n"
    )
    _ = RunGit("commit", "-qam", "proposal")
    HeadSha = RunGit("rev-parse", "HEAD")
    _ = RunGit("checkout", "--detach", BaseSha)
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
