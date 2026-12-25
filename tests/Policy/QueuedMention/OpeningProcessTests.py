import json as JsonTools
from pathlib import Path

from tests.Policy.QueuedMention.DispatchOpening import DispatchOpening
from tests.Policy.QueuedMention.OpeningFixture import OpeningFixture
from tests.Policy.QueuedMention.RunReviewStage import RunReviewStage


# forged dispatch inputs and changed fork revisions must fail before entering the protected queue
def CheckRejected(TmpPath: Path) -> None:
    Settings = OpeningFixture(TmpPath)
    Admit = str(Path(Settings["PYTHONPATH"]) / "Admit.py")
    EventPath = TmpPath / "Event.json"
    Original = DispatchOpening(TmpPath, Settings)
    for Field, Change in (
        ("head_sha", "c" * 40),
        ("head_repository_id", 5),
        ("base_ref", "release"),
        ("repository_id", 8),
        ("id", 1),
        ("number", True),
    ):
        Event = JsonTools.loads(Original)
        Opening = JsonTools.loads(Event["inputs"]["opening"])
        Opening[Field] = Change
        Event["inputs"]["opening"] = JsonTools.dumps(Opening)
        _ = EventPath.write_text(JsonTools.dumps(Event))
        assert RunReviewStage(Settings, Admit) == "allowed=false\n"
    for Inputs in (
        {"pull": "611"},
        {"opening": "611"},
        {"opening": "{"},
        {**JsonTools.loads(Original)["inputs"], "comment": "27"},
    ):
        Event = JsonTools.loads(Original)
        Event["inputs"] = Inputs
        _ = EventPath.write_text(JsonTools.dumps(Event))
        assert RunReviewStage(Settings, Admit) == "allowed=false\n"
    _ = EventPath.write_text(Original)
    for Label, Value in (
        ("GITHUB_RUN_ATTEMPT", "2"),
        ("GITHUB_ACTOR_ID", "17"),
        ("GITHUB_EVENT_NAME", "pull_request_target"),
        ("GITHUB_REF", "refs/heads/proposal"),
    ):
        Saved = Settings[Label]
        Settings[Label] = Value
        assert RunReviewStage(Settings, Admit) == "allowed=false\n"
        Settings[Label] = Saved


# opening admission must survive a real queue reload and consume only the chosen immutable proposal
def CheckOpening(TmpPath: Path) -> None:
    Settings = OpeningFixture(TmpPath)
    Scripts = Path(Settings["PYTHONPATH"])
    _ = (TmpPath / "Event.json").write_text(DispatchOpening(TmpPath, Settings))
    assert RunReviewStage(Settings, str(Scripts / "Admit.py")) == "allowed=true\n"
    assert (
        RunReviewStage(Settings, str(Scripts / "PollMentions.py"), "--queued")
        == "opening=true\n"
    )
    assert RunReviewStage(Settings, str(Scripts / "Prepare.py")).endswith(
        "ready=true\n"
    )
    Context = JsonTools.loads((TmpPath / "ReviewInput/Context.json").read_text())
    assert Context["mention_comment"] is None
    assert Context["evidence"]["head_repository_id"] == 2
    assert Context["evidence"]["opening"] is True
    assert (TmpPath / "AGENTS.md").read_text().startswith("Only administrators")
    assert RunReviewStage(Settings, "-m", "Runtime.SelectRuntime") == "run=true\n"
    RoutesPath = TmpPath / "Routes.json"
    Routes = JsonTools.loads(RoutesPath.read_text())
    Config = JsonTools.loads(
        (TmpPath / ".agents/skills/standard-pr-practice/ReviewBot.json").read_text()
    )
    SettingsData = Config["AccountReview"]
    Receipt = {
        "app": {"id": 0},
        "name": SettingsData["CheckName"],
        "external_id": Context["evidence"]["review_id"],
    }
    Routes[
        f"repos/example/repository/commits/{Context['evidence']['head_sha']}/check-runs"
    ]["check_runs"].append(Receipt)
    _ = RoutesPath.write_text(JsonTools.dumps(Routes))
    assert RunReviewStage(Settings, "-m", "Runtime.SelectRuntime") == "run=true\n"
    Receipt["app"] = {"id": SettingsData["AppId"]}
    _ = RoutesPath.write_text(JsonTools.dumps(Routes))
    assert RunReviewStage(Settings, "-m", "Runtime.SelectRuntime") == "run=false\n"
    assert "/collaborators/" not in (TmpPath / "Calls.jsonl").read_text()
