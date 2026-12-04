# SPDX-License-Identifier: MIT
# SPDX-FileCopyrightText: Copyright (c) 2026 Odin Glynn-Martin, Stephen Harcourt, James Harcourt
from importlib import import_module as ImportModule
from pathlib import Path as FilePath
import sys as SystemRuntime
from time import monotonic as ClockTime, sleep as PausePeer, time as WallTime
from typing import cast as CastValue

from tests.Research.Windows.PhaseCoordination.PhaseQueueTypes import (
    PeerProcess,
    PhaseBudget,
)


# actual owned peers exercise capacity admission without launching a cad application
class QueueSession:

    # each probe owns its capacity monitor and disposable peer directory
    def __init__(self, RootPath: FilePath, Capacity: PhaseBudget) -> None:
        super().__init__()
        self.RootPath = RootPath
        self.Capacity = Capacity

    # a real child holds the slot until its explicit filesystem gate opens
    def RunPhase(
        self,
        GroupName: str,
        PhaseName: str,
        GatePath: FilePath | None = None,
        Outcome: str = "success",
    ) -> None:
        Processes = ImportModule("EncoderRoundTrip.DesktopProcess")
        ReadyPath = self.RootPath / f"{GroupName}-{PhaseName}.ready"
        ReadyPath.unlink(missing_ok=True)
        PeerPath = FilePath(__file__).with_name("PhaseQueuePeer.py")

        # controlled peers retain the production launch and ownership boundaries
        def LaunchPeer() -> tuple[tuple[float, PeerProcess], int]:
            Process = CastValue(
                PeerProcess,
                Processes.DesktopProcess(
                    [
                        PeerBinary(),
                        "-B",
                        str(PeerPath),
                        ReadyPath.name,
                        GatePath.name if GatePath is not None else "",
                        Outcome,
                    ],
                    self.RootPath,
                ),
            )
            return (WallTime(), Process), 0

        GroupPath = self.RootPath / GroupName
        with self.Capacity.admit_phase(
            GroupPath, PhaseName, LaunchPeer, file_count=1
        ) as (_, Process):
            ExitCode = RunOwned(
                self.Capacity, Process, ReadyPath, 0 if Outcome == "success" else 3
            )
            self.Capacity.phase_finished(GroupPath, PhaseName, ExitCode == 0)

    # marker waiting remains available on the scenario session
    def AwaitMarker(self, NameValue: str) -> None:
        WaitMarker(self.RootPath, NameValue)

    # waiting workloads establish contention before the owner releases its slot
    def AwaitQueued(self, CountValue: int) -> None:
        Deadline = ClockTime() + 15
        while True:
            with self.Capacity.condition:
                Queued = sum(self.Capacity.waiting_workloads.values())
            if Queued >= CountValue:
                return
            assert ClockTime() < Deadline
            PausePeer(0.01)


# acknowledgement proves the process under observation is the held peer
def AwaitReady(
    Capacity: PhaseBudget, Process: PeerProcess, ReadyPath: FilePath
) -> None:
    Deadline = ClockTime() + 15
    while not ReadyPath.exists():
        assert Process.poll() is None
        assert ClockTime() < Deadline
        PausePeer(0.01)
    assert int(ReadyPath.read_text(encoding="ascii")) == Process.pid
    Capacity.attached(Process)


# every probe confirms exit before releasing the real admission lane
def RunOwned(
    Capacity: PhaseBudget, Process: PeerProcess, ReadyPath: FilePath, ExpectedCode: int
) -> int:
    Capacity.track(Process, "work")
    try:
        AwaitReady(Capacity, Process, ReadyPath)
        ExitCode = Process.wait(timeout=25)
        assert ExitCode == ExpectedCode
        return ExitCode
    finally:
        try:
            if Process.poll() is None:
                _ = Process.kill()
                _ = Process.wait(timeout=10)
            Capacity.untrack(Process, representative=False)
        finally:
            Process.close()


# marker deadlines avoid busy waiting while real peers establish readiness
def WaitMarker(RootPath: FilePath, NameValue: str) -> None:
    Deadline = ClockTime() + 15
    while not (RootPath / NameValue).exists():
        assert ClockTime() < Deadline
        PausePeer(0.01)


# the direct interpreter avoids the separate windows virtual environment redirector
def PeerBinary() -> str:
    Executable = getattr(SystemRuntime, "_base_executable", SystemRuntime.executable)
    if not isinstance(Executable, str):
        raise TypeError("base interpreter path must be text")
    return Executable
