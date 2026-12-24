import json as JsonTools
import subprocess as ProcessTools
import sys as SysTools
from pathlib import Path

from tests.Policy.QueuedMention.OpeningFixture import OpeningFixture


# opening admission must survive a real queue reload and consume only the chosen immutable proposal
def CheckOpening(TmpPath: Path) -> None:
    Settings = OpeningFixture(TmpPath)
    Scripts = Path(Settings["PYTHONPATH"])
    Output = TmpPath / "Output.txt"

    # every stage must run in a fresh process with only the recorded forge available
    def RunStage(*Arguments: str) -> str:
        _ = Output.write_text("")
        Result = ProcessTools.run(
            [SysTools.executable, *Arguments],
            cwd=TmpPath,
            env=Settings,
            text=True,
            capture_output=True,
            timeout=30,
        )
        assert Result.returncode == 0, Result.stderr
        return Output.read_text()

    Admit = str(Scripts / "Admit.py")
    EventPath = TmpPath / "Event.json"
    Workflow = (Scripts.parents[1] / "workflows/ReviewRequest.yml").read_text()
    Fixture = Path(__file__).with_name("DispatchFixture.cjs").read_text()

    # the protected handler must consume the exact metadata emitted by the checked in dispatcher
    def RunDispatch(Action: str) -> str:
        Dispatch = ProcessTools.run(
            ["node", "-", Action],
            input=Fixture
            + "\n(async () => {\n"
            + Workflow.split("script: |\n", 1)[1]
            + "\n})();\n",
            cwd=TmpPath,
            env=Settings,
            text=True,
            capture_output=True,
            timeout=15,
        )
        assert Dispatch.returncode == 0, Dispatch.stderr
        return Dispatch.stdout

    for Action in ("reopened", "synchronize", "edited", "ready_for_review"):
        assert RunDispatch(Action) == ""
    Original = RunDispatch("opened")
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
        assert RunStage(Admit) == "allowed=false\n"
    for Inputs in (
        {"pull": "611"},
        {"opening": "611"},
        {"opening": "{"},
        {**JsonTools.loads(Original)["inputs"], "comment": "27"},
    ):
        Event = JsonTools.loads(Original)
        Event["inputs"] = Inputs
        _ = EventPath.write_text(JsonTools.dumps(Event))
        assert RunStage(Admit) == "allowed=false\n"
    _ = EventPath.write_text(Original)
    for Label, Value in (
        ("GITHUB_RUN_ATTEMPT", "2"),
        ("GITHUB_ACTOR_ID", "17"),
        ("GITHUB_EVENT_NAME", "pull_request_target"),
        ("GITHUB_REF", "refs/heads/proposal"),
    ):
        Saved = Settings[Label]
        Settings[Label] = Value
        assert RunStage(Admit) == "allowed=false\n"
        Settings[Label] = Saved
    assert RunStage(Admit) == "allowed=true\n"
    assert RunStage(str(Scripts / "PollMentions.py"), "--queued") == "opening=true\n"
    assert RunStage(str(Scripts / "Prepare.py")).endswith("ready=true\n")
    Context = JsonTools.loads((TmpPath / "ReviewInput/Context.json").read_text())
    assert Context["mention_comment"] is None
    assert Context["evidence"]["head_repository_id"] == 2
    assert Context["evidence"]["opening"] is True
    assert (TmpPath / "AGENTS.md").read_text().startswith("Only administrators")
    assert RunStage("-m", "Runtime.SelectRuntime") == "run=true\n"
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
    assert RunStage("-m", "Runtime.SelectRuntime") == "run=true\n"
    Receipt["app"] = {"id": SettingsData["AppId"]}
    _ = RoutesPath.write_text(JsonTools.dumps(Routes))
    assert RunStage("-m", "Runtime.SelectRuntime") == "run=false\n"
    assert "/collaborators/" not in (TmpPath / "Calls.jsonl").read_text()
