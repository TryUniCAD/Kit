from json import loads as LoadJson
from pathlib import Path as FilePath
from subprocess import run as RunProcess

import pytest as Pytest


# real workflow entry processes must preserve requests and reject uncertain admission or deployment metadata
@Pytest.mark.parametrize(
    "CaseName",
    (
        "budget-new",
        "budget-audit",
        "budget-previous",
        "budget-previous-minimum",
        "budget-live",
        "budget-team",
        "budget-single",
        "budget-team-macos",
        "budget-legacy",
        "budget-uncontrolled",
        "budget-five",
        "budget-minimum",
        "budget-wait",
        "budget-rules-error",
        "budget-invalid",
        "budget-error",
        "admit-empty",
        "admit-busy",
        "admit-stale",
        "admit-timeout",
        "admit-error",
        "lanes-a",
        "lanes-b",
        "lanes-c",
        "lanes-d",
        "lanes-pull",
        "lanes-missing",
        "lanes-error",
    ),
)
def CheckScheduler(CaseName: str) -> None:
    ScriptPath = FilePath(__file__).with_name("RunScheduling.cjs")
    Outcome = RunProcess(
        ["node", str(ScriptPath), CaseName],
        capture_output=True,
        text=True,
        check=False,
        timeout=20,
    )
    Failures = {
        "budget-invalid": "Unsupported shared runner budget",
        "budget-single": "Unsupported shared runner budget",
        "budget-team-macos": "Unsupported shared runner budget",
        "lanes-missing": "could not count candidate ancestors",
        "lanes-error": "Lane API unavailable",
        "budget-error": "Budget API unavailable",
        "admit-error": "Admission API unavailable",
        "admit-timeout": "Manual audit admission timed out",
    }
    assert Outcome.returncode == int(CaseName in Failures), Outcome.stderr
    if CaseName in Failures:
        assert Failures[CaseName] in Outcome.stderr
        return
    Evidence = LoadJson(Outcome.stdout)
    if CaseName.startswith("lanes-"):
        assert Evidence["Outputs"] == {
            "prefix": {"lanes-b": "B-", "lanes-c": "C-", "lanes-d": "D-"}.get(
                CaseName, ""
            )
        }
        assert Evidence["Requests"] == int(CaseName != "lanes-pull")
        return
    if CaseName.startswith("budget-"):
        Shards = LoadJson(Evidence["Outputs"]["native"])
        if CaseName in {"budget-legacy", "budget-previous-minimum"}:
            Count, Target, Limit = 4, "0", "1200"
        elif CaseName in {"budget-previous", "budget-team", "budget-audit"}:
            Count = 4 if CaseName == "budget-audit" else 5
            Target, Limit = "600", "500"
            assert Evidence["Requests"] > 0
        else:
            Count, Target, Limit = 12, "300", "250"
            assert Evidence["Requests"] == 0
        assert Shards == [
            {"group": f"shard-{Index + 1}", "index": Index} for Index in range(Count)
        ]
        assert Evidence["Outputs"]["count"] == str(Count)
        assert Evidence["Outputs"]["runtime-target"] == Target
        assert Evidence["Outputs"]["max-tests"] == Limit
        return
    assert Evidence["Pauses"] == int(CaseName in {"admit-busy", "admit-stale"})
