# SPDX-License-Identifier: MIT
# SPDX-FileCopyrightText: Copyright (c) 2026 Odin Glynn-Martin, Stephen Harcourt, James Harcourt
from concurrent.futures import ThreadPoolExecutor
from importlib import import_module as ImportModule
from json import loads as DecodeJson
from os import environ as ProcessEnv, pathsep as PathSep
from pathlib import Path as FilePath
from subprocess import run as RunProcess
from sys import argv as Arguments, executable as PythonBinary, platform as HostPlatform
from tempfile import TemporaryDirectory
from typing import cast as CastValue

from tests.Research.Windows.PhaseCoordination.PhaseQueueTypes import (
    PhaseBudget,
    SessionPort,
)

from pytest import mark as MarkTests

# source owned imports keep process probes on the revision under verification
KRepoRoot = FilePath(__file__).resolve().parents[4]


# a queued author must not win the gap before its predecessor publishes fresh work
def RunAtomic(Session: SessionPort, RootPath: FilePath, ModeValue: str) -> None:
    GatePath = RootPath / "Release"
    with ThreadPoolExecutor(max_workers=2) as Workers:
        FirstJob = Workers.submit(Session.RunPhase, "Alpha", "first", GatePath)
        Session.AwaitMarker("Alpha-first.ready")
        AuthorJob = Workers.submit(Session.RunPhase, "Bravo", "first")
        Session.AwaitQueued(1)
        GatePath.touch()
        FirstJob.result(timeout=30)
        if ModeValue == "Atomic":
            Session.RunPhase("Alpha", "second")
        elif ModeValue == "Cancel":
            Session.Capacity.phase_cancel(RootPath / "Alpha")
        AuthorJob.result(timeout=30)
        Session.Capacity.phase_cancel(RootPath / "Alpha")
        Session.Capacity.phase_cancel(RootPath / "Bravo")


# bounded verifier bursts must leave an opportunity for an already queued author
def RunFair(Session: SessionPort, RootPath: FilePath) -> None:
    for GroupName in ("Alpha", "Bravo", "Charlie"):
        Session.RunPhase(GroupName, "first")
    GatePath = RootPath / "Release"
    with ThreadPoolExecutor(max_workers=4) as Workers:
        FirstJob = Workers.submit(Session.RunPhase, "Alpha", "second", GatePath)
        Session.AwaitMarker("Alpha-second.ready")
        MoreJobs = [
            Workers.submit(Session.RunPhase, GroupName, PhaseName)
            for GroupName, PhaseName in (
                ("Bravo", "second"),
                ("Charlie", "second"),
                ("Delta", "first"),
            )
        ]
        Session.AwaitQueued(3)
        GatePath.touch()
        FirstJob.result(timeout=30)
        for Pending in MoreJobs:
            Pending.result(timeout=30)
    for GroupName in ("Alpha", "Bravo", "Charlie", "Delta"):
        Session.Capacity.phase_cancel(RootPath / GroupName)


# persisted ordering and cancellation evidence is inspected outside the monitor lifetime
def InspectOrder(RootPath: FilePath, ModeValue: str) -> None:
    Events = [
        DecodeJson(LineValue)
        for LineValue in (RootPath / "PhaseScheduling.jsonl").read_text().splitlines()
    ]
    Granted = [
        (FilePath(EventRow["group"]).name, EventRow["phase"])
        for EventRow in Events
        if EventRow["event"] == "admitted"
    ]
    if ModeValue == "Atomic":
        assert Granted == [("Alpha", "first"), ("Alpha", "second"), ("Bravo", "first")]
    elif ModeValue in {"Retry", "Recapture"}:
        assert [PhaseName for _, PhaseName in Granted] == (
            ["first", "second", "second"]
            if ModeValue == "Retry"
            else ["first", "second", "first", "second"]
        )
    elif ModeValue == "Fair":
        assert Granted[3:] == [
            ("Alpha", "second"),
            ("Bravo", "second"),
            ("Delta", "first"),
            ("Charlie", "second"),
        ]
    else:
        assert Granted == [("Alpha", "first"), ("Bravo", "first")]
    if ModeValue == "Expire":
        ExitTime = next(
            EventRow["elapsed_seconds"]
            for EventRow in Events
            if EventRow["event"] == "owned_exit"
        )
        Admission = next(
            EventRow["elapsed_seconds"]
            for EventRow in Events
            if EventRow["event"] == "admitted"
            and FilePath(EventRow["group"]).name == "Bravo"
        )
        assert 2 <= Admission - ExitTime < 10
    Summary = DecodeJson((RootPath / "PhaseScheduling.json").read_bytes())
    assert Summary["remaining_intents"] == []
    assert all(
        EventRow["pid"] > 0 for EventRow in Events if EventRow["event"] == "admitted"
    )


# real peer processes exercise ordering expiration and fair handoff without cad
@MarkTests.skipif(HostPlatform != "win32", reason="Windows process admission")
@MarkTests.parametrize(
    "ModeValue", ("Atomic", "Cancel", "Expire", "Fair", "Retry", "Recapture")
)
def CheckPhaseOrder(ModeValue: str) -> None:
    Process = RunProcess(
        [PythonBinary, "-B", str(FilePath(__file__).resolve()), ModeValue],
        cwd=KRepoRoot,
        env={
            **ProcessEnv,
            "PYTHONPATH": PathSep.join(
                (str(KRepoRoot), str(KRepoRoot / "re/automation"))
            ),
        },
        capture_output=True,
        text=True,
        check=False,
        timeout=60,
    )
    assert Process.returncode == 0, Process.stdout + Process.stderr


# failed verifier peers retain or replace their baseline through actual fresh processes
def RunRetry(Session: SessionPort, RootPath: FilePath, ModeValue: str) -> None:
    Session.RunPhase("Alpha", "first")
    Baseline = RootPath / "Alpha.baseline"
    Original = Baseline.read_bytes()
    Outcome = "changed" if ModeValue == "Recapture" else "failure"
    Session.RunPhase("Alpha", "second", Outcome=Outcome)
    if ModeValue == "Recapture":
        assert Baseline.read_text(encoding="ascii") == "changed"
        Session.RunPhase("Alpha", "first")
        assert Baseline.read_bytes() != Original
    else:
        assert Baseline.read_bytes() == Original
    Current = Baseline.read_bytes()
    Session.RunPhase("Alpha", "second")
    assert Baseline.read_bytes() == Current
    Session.Capacity.phase_cancel(RootPath / "Alpha")


# each scenario owns the actual monitor and all disposable process artifacts
def RunProbe(ModeValue: str) -> None:
    Capacity = ImportModule("CaptureTools.Catalogue.SolidWorks.CatalogueCapacity")
    Peers = ImportModule("PhaseQueueSession")
    with TemporaryDirectory(prefix="CataloguePhases") as Temporary:
        RootPath = FilePath(Temporary)
        with Capacity.CatalogueCapacity(RootPath, 1) as Monitor:
            Session = CastValue(
                SessionPort,
                Peers.QueueSession(RootPath, CastValue(PhaseBudget, Monitor)),
            )
            if ModeValue == "Fair":
                RunFair(Session, RootPath)
            elif ModeValue in {"Retry", "Recapture"}:
                RunRetry(Session, RootPath, ModeValue)
            else:
                RunAtomic(Session, RootPath, ModeValue)
        InspectOrder(RootPath, ModeValue)


if __name__ == "__main__":
    RunProbe(
        {
            Value: Value
            for Value in ("Atomic", "Cancel", "Expire", "Fair", "Retry", "Recapture")
        }[Arguments[1]]
    )
