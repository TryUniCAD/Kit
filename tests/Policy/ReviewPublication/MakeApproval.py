import json as JsonTools
from pathlib import Path
from time import time
from typing import cast

from tests.Policy.ReviewPublication.CreateInput import CreateInput


# publisher cases bind recorded live state and reports to the same immutable request metadata
def MakeApproval(
    RootPath: Path, CaseName: str
) -> tuple[dict[str, object], dict[str, object], dict[str, object], dict[str, object]]:
    Context, Report = CreateInput(RootPath, "clean")
    Config = JsonTools.loads(
        (RootPath / ".agents/skills/standard-pr-practice/ReviewBot.json").read_text()
    )
    Context.update(
        {
            "title": "Recorded delivery",
            "body": "Recorded scope",
            "review_target": time() + 300,
        }
    )
    cast(dict[str, object], Context["evidence"]).update(
        {
            "pull_number": 123,
            "repository_id": 123,
            "head_repository_id": 456 if CaseName in ("opening", "moved") else 123,
            "base_ref": "main",
            "authorized_request": True,
        }
    )
    if CaseName == "late":
        Context["review_target"] = 0
    if CaseName == "partial":
        Context["input_complete"] = False
        Report["complete"] = False
    if CaseName == "scope":
        Report["scope_matches"] = False
    if CaseName == "unsupported":
        Report.update(score=3, summary="Could not confirm who can edit the record.")
    if CaseName.startswith("scoped-"):
        cast(dict[str, object], Context["review_runtime"])[
            "review_mode"
        ] = "adaptive-diff"
        Context["input_complete"] = False
        Context["review_scope"] = {
            "selected_files": 16,
            "changed_files": 1832,
            "outside_scope_files": 1816,
            "planning_input_files": 0,
            "material_excluded": ["Evidence.md"],
        }
        Report.update(
            score=4 if CaseName == "scoped-four" else 5,
            scope_matches=False,
            complete=CaseName != "scoped-incomplete",
        )
        if CaseName == "scoped-blocking":
            Report["findings"] = [
                {
                    "priority": "P2",
                    "path": "Source.py",
                    "line": 2,
                    "title": "Introduced error",
                    "body": "Concrete changed-code process finding",
                }
            ]
        if CaseName == "scoped-failed":
            Report.update(
                score=None,
                summary="The reviewer failed before returning an assessment. Check the workflow run and request another review.",
            )
    RepoData = {"full_name": "example/repository", "id": 123}
    if CaseName == "opening":
        Context["mention_comment"] = None
        cast(dict[str, object], Context["evidence"])["opening"] = True
    Fixture: dict[str, object] = {
        "ci": "failed" if CaseName == "failed" else "pending",
        "withdrawal": CaseName == "withdrawal",
        "reviewer": Config["Reviewers"][0],
        "pull": {
            "state": "open",
            "head": {
                "sha": "c" * 40 if CaseName == "stale" else "a" * 40,
                "repo": (
                    {"full_name": "contributor/repository", "id": 456}
                    if CaseName == "opening"
                    else RepoData
                ),
            },
            "base": {"ref": "main", "repo": RepoData},
            "title": Context["title"],
            "body": Context["body"],
            "draft": CaseName in ("draft", "withdrawal"),
            "mergeable": None if CaseName == "unknown" else CaseName != "conflict",
        },
    }
    return Config, Context, Report, Fixture
