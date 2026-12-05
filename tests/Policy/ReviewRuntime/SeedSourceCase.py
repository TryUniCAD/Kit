import subprocess as ProcessTools
from pathlib import Path


# source fixtures require an independent committed policy revision whose inline content exceeds the existing cap
def SeedSourceCase(TmpPath: Path) -> str:
    for Arguments in (
        ["init", "-q", "--initial-branch=fix/review-source-fixture"],
        ["config", "user.name", "Review process"],
        ["config", "user.email", "review@example.invalid"],
    ):
        _ = ProcessTools.run(
            ["git", *Arguments], cwd=TmpPath, check=True, capture_output=True
        )
    Policies = {
        "AGENTS.md": 24100,
        "Roadmap.md": 12598,
        ".agents/skills/standard-pr-practice/SKILL.md": 53690,
        "Documentation/Planning/Generated/Tasks.md": 79648,
        "Documentation/Planning/Generated/Deliveries.md": 28149,
        "Documentation/Reference/Operations/CadSuccessCriteria.md": 10778,
    }
    for FileName, ByteCount in Policies.items():
        TargetPath = TmpPath / FileName
        TargetPath.parent.mkdir(parents=True, exist_ok=True)
        Payload = (FileName + " trusted fixture policy\n").encode()
        _ = TargetPath.write_bytes(
            (Payload * (ByteCount // len(Payload) + 1))[:ByteCount]
        )
    _ = ProcessTools.run(
        ["git", "add", "."], cwd=TmpPath, check=True, capture_output=True
    )
    _ = ProcessTools.run(
        ["git", "commit", "-qm", "trusted source policy"],
        cwd=TmpPath,
        check=True,
        capture_output=True,
    )
    return ProcessTools.run(
        ["git", "rev-parse", "HEAD"],
        cwd=TmpPath,
        check=True,
        capture_output=True,
        text=True,
    ).stdout.strip()
