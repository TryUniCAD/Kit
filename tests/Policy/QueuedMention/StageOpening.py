import subprocess as ProcessTools
from pathlib import Path


# immutable fork objects and a detached base expose accidental checkout of proposed policy
def StageOpening(WorkPath: Path, Settings: dict[str, str]) -> tuple[str, str]:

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
    return BaseSha, HeadSha
