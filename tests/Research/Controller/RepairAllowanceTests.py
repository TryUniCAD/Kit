# SPDX-License-Identifier: LicenseRef-PolyForm-Strict-1.0.0
# SPDX-FileCopyrightText: Copyright (c) 2026 Parashell, Odin Glynn-Martin
#
# This SPDX license identifier and copyright notice must not be
# removed, altered, or obscured. Doing so is a material breach of
# the PolyForm Strict License 1.0.0 and voids all licenses granted
# to you under it immediately and permanently.

from contextlib import nullcontext as LocalScope
from importlib import import_module as ImportModule
from pathlib import Path as FilePath
from sys import argv as Arguments, modules as Modules, path as SearchPath
from types import ModuleType
from unittest.mock import Mock as TestDouble, patch as Patch

from pytest import mark as TestMark


# imports from the standalone dispatcher must not leak into unrelated test modules
def LoadDispatcher() -> ModuleType:
    Scripts = FilePath(__file__).resolve().parents[3] / "re/automation"
    with Patch.dict(Modules), Patch("sys.path", [str(Scripts), *SearchPath]):
        return ImportModule("RepairDispatch")


# legacy refusals can precede a concurrent ticket's terminal log record
def CheckImportedDeferrals(TmpPath: FilePath) -> None:
    Dispatcher = LoadDispatcher()
    Notice = "provider unavailable, retaining attempt for later"
    Dispatcher.Log(TmpPath, "running attempt 1 gpt-test recipes=other")
    for _ in range(16):
        Dispatcher.Log(TmpPath, "waiting attempt 1 gpt-test recipes=first,second")
        Dispatcher.Log(TmpPath, Notice)
    Dispatcher.Log(TmpPath, "running attempt 1 failed: rejected")
    Dispatcher.Log(TmpPath, "waiting attempt 1 gpt-test recipes=first,second")
    Dispatcher.Log(TmpPath, "waiting accepted revision")
    Dispatcher.Log(TmpPath, "third attempt 1 gpt-test recipes=third")
    Dispatcher.Log(TmpPath, "fourth attempt 1 gpt-test recipes=fourth")
    Dispatcher.Log(TmpPath, Notice)
    Dispatcher.Publish(
        TmpPath / "Usage/third-1.json",
        {"task": "third", "attempt": 1, "outcome": "provider_unavailable"},
    )
    assert Dispatcher.RecipeRuns(TmpPath) == {
        Name: {"stage": None, "runs": 1}
        for Name in ("other", "first", "second", "fourth")
    }


# the command must persist only actual starts even when setup or the provider fails
@TestMark.parametrize(
    "Fault,Expected",
    (
        ("worktree", 0),
        ("snapshot", 0),
        ("baseline", 0),
        ("resources", 0),
        ("gap", 0),
        ("launch", 0),
        ("resume", 0),
        ("defer", 0),
        ("failed", 1),
    ),
)
def CheckRunBoundary(TmpPath: FilePath, Fault: str, Expected: int) -> None:
    Dispatcher = LoadDispatcher()
    Repairs = TmpPath / "Repairs"
    Ticket = {
        "id": "a" * 24,
        "class": "capture",
        "stage": "read",
        "owner_commit": "b" * 40,
    }
    Dispatcher.Publish(Repairs / "Classes.json", {"tickets": {"part": Ticket["id"]}})
    Dispatcher.Publish(Repairs / "part/Ticket.json", Ticket)
    Windows = TestDouble()
    Process = Windows.WindowsProcess.return_value
    Process.wait.return_value = 75 if Fault == "defer" else 1
    if Fault == "launch":
        Windows.WindowsProcess.side_effect = OSError("creation failed")
    if Fault == "resume":
        Process.resume.side_effect = OSError("release failed")
    Tree = TestDouble(return_value=LocalScope(TmpPath))
    if Fault == "worktree":
        Tree.side_effect = OSError("worktree failed")
    Replay = TestDouble()
    if Fault == "baseline":
        Replay.side_effect = ValueError("baseline failed")

    # another dispatcher may consume the last shared slot during baseline replay
    def SpendGapAllowance(*Inputs: object) -> None:
        assert Inputs
        Dispatcher.Publish(Repairs / "GapRuns.json", {"part": 16})

    if Fault == "gap":
        Replay.side_effect = SpendGapAllowance
    Resources = TestDouble(return_value=None)
    if Fault == "resources":
        Resources.side_effect = [None, None, "memory reserve", "memory reserve"]
    Cli = [
        Arguments[0],
        "--output",
        str(TmpPath),
        "--worktrees",
        str(TmpPath),
        "--attempts",
        "1",
        "--once",
        "--agent-command",
        "offline",
    ]
    with (
        Patch.dict(Modules, WindowsProcess=Windows),
        Patch.object(Dispatcher, "Lock", LocalScope),
        Patch.object(Dispatcher, "ResourceHold", Resources),
        Patch.object(Dispatcher, "Worktree", Tree),
        Patch.object(Dispatcher, "Snapshot", return_value=int(Fault != "snapshot")),
        Patch.object(Dispatcher, "Replay", Replay),
        Patch("sys.argv", Cli),
    ):
        Dispatcher.Main()
    assert Dispatcher.RecipeRuns(Repairs)["part"]["runs"] == Expected
    assert Process.wait.call_count == int(Fault in ("defer", "failed"))
    (Repairs / "RecipeRuns.json").unlink()
    assert Dispatcher.RecipeRuns(Repairs).get("part", {}).get("runs", 0) == Expected
