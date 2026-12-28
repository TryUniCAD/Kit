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


# legacy refusals can precede the final log record of a concurrent ticket
def CheckDeferrals(TmpPath: FilePath) -> None:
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
        Recipe: {"stage": None, "runs": 1}
        for Recipe in ("other", "first", "second", "fourth")
    }


# creation and resume failures must be distinguishable from a completed provider run
def ProcessPair(Fault: str) -> tuple[TestDouble, TestDouble]:
    Process = TestDouble(
        wait=TestDouble(return_value=75 if Fault == "defer" else 1),
        resume=TestDouble(
            side_effect=OSError("release failed") if Fault == "resume" else None
        ),
    )
    Factory = TestDouble(
        return_value=Process,
        side_effect=OSError("creation failed") if Fault == "launch" else None,
    )
    return TestDouble(WindowsProcess=Factory), Process


# single tickets rely on the dispatcher to supply the recipe mapping used for scheduling
def PublishTicket(Dispatcher: ModuleType, Repairs: FilePath) -> dict[str, str]:
    Ticket = {
        "id": "a" * 24,
        "class": "capture",
        "stage": "read",
        "owner_commit": "b" * 40,
    }
    Dispatcher.Publish(Repairs / "Classes.json", {"tickets": {"part": Ticket["id"]}})
    Dispatcher.Publish(Repairs / "part/Ticket.json", Ticket)
    return Ticket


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
def CheckRunStart(TmpPath: FilePath, Fault: str, Expected: int) -> None:
    Dispatcher = LoadDispatcher()
    Repairs = TmpPath / "Repairs"
    Ticket = PublishTicket(Dispatcher, Repairs)
    assert Dispatcher.Pending(Repairs, {}, set()) == [
        {**Ticket, "recipes": {"part": Ticket["id"]}}
    ]
    Windows, Process = ProcessPair(Fault)
    Worktree = TestDouble(
        return_value=LocalScope(TmpPath),
        side_effect=OSError("worktree failed") if Fault == "worktree" else None,
    )

    # another dispatcher may consume the last shared slot during baseline replay
    def SpendSlot(*Inputs: object) -> None:
        assert Inputs
        Dispatcher.Publish(Repairs / "GapRuns.json", {"part": 16})

    Replay = TestDouble(
        side_effect=(
            SpendSlot
            if Fault == "gap"
            else ValueError("baseline failed") if Fault == "baseline" else None
        )
    )
    Resources = TestDouble(
        return_value=None,
        side_effect=(
            [None, None, "memory reserve", "memory reserve"]
            if Fault == "resources"
            else None
        ),
    )
    Command = [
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
        Patch.object(Dispatcher, "Worktree", Worktree),
        Patch.object(Dispatcher, "Snapshot", return_value=int(Fault != "snapshot")),
        Patch.object(Dispatcher, "Replay", Replay),
        Patch("sys.argv", Command),
    ):
        Dispatcher.Main()
        assert Dispatcher.RecipeRuns(Repairs)["part"]["runs"] == Expected
        assert Process.wait.call_count == int(Fault in ("defer", "failed"))
        (Repairs / "RecipeRuns.json").unlink()
        assert Dispatcher.RecipeRuns(Repairs).get("part", {}).get("runs", 0) == Expected
        if Fault == "gap":
            Process.resume.assert_not_called()
            assert Dispatcher.Read(Repairs / "DispatchState.json") == {Ticket["id"]: 0}
            assert not (Repairs / "ProviderRetry.json").exists()
            Dispatcher.Publish(Repairs / "RecipeRuns.json", {})
            Dispatcher.Main()
            Process.resume.assert_called_once()
            assert Dispatcher.Read(Repairs / "DispatchState.json") == {Ticket["id"]: 1}
            assert Dispatcher.RecipeRuns(Repairs)["part"]["runs"] == 1
