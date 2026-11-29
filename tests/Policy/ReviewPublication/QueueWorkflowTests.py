from pathlib import Path

from yaml import safe_load


# workflow policy must preserve live admission and early acknowledgement without expiring request transport
def CheckQueueFlow() -> None:
    RootPath = Path(__file__).resolve().parents[3]
    Workflow = safe_load((RootPath / ".github/workflows/AccountReview.yml").read_text())
    JobMaps = Workflow["jobs"]
    assert JobMaps["acknowledge"]["needs"] == "admit"
    assert "concurrency" not in JobMaps["acknowledge"]
    assert "CODEX_AUTH_JSON" not in str(JobMaps["acknowledge"])
    assert "secrets." not in str(JobMaps["admit"])
    assert JobMaps["review"]["needs"] == "admit"
    assert set(JobMaps["react"]["needs"]) == {"admit", "acknowledge", "review"}
    assert JobMaps["review"]["environment"] == "AccountReview"
    assert JobMaps["review"]["concurrency"]["group"] == "account-review-auth"
    Commands = [Stage.get("run", "") for Stage in JobMaps["review"]["steps"]]
    assert (
        Commands.index("python .github/scripts/Review/PollMentions.py")
        < Commands.index("python .github/scripts/Review/Prepare.py")
        < Commands.index("python .github/scripts/Review/RunModel.py")
    )
    for JobData in JobMaps.values():
        for StepData in JobData["steps"]:
            if str(StepData.get("uses", "")).startswith("actions/download-artifact@"):
                assert StepData.get("with", {}).get("name") != "ReviewRequest"
