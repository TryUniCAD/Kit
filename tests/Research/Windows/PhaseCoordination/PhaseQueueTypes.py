# SPDX-License-Identifier: MIT
# SPDX-FileCopyrightText: Copyright (c) 2026 Odin Glynn-Martin, Stephen Harcourt, James Harcourt
from collections.abc import Callable, Mapping
from contextlib import AbstractContextManager
from pathlib import Path
from threading import Condition
from typing import Protocol


# owned peers expose only process operations exercised across the kernel boundary
class PeerProcess(Protocol):
    pid: int

    # exit polling distinguishes live ownership from a completed peer
    def poll(self) -> int | None:
        raise TypeError("peer must provide exit polling")

    # held process waits establish the actual terminal return code
    def wait(self, timeout: int) -> int:
        raise TypeError("peer must provide held exit wait")

    # failure cleanup only terminates the held owned process
    def kill(self) -> bool:
        raise TypeError("peer must provide owned termination")

    # completed peers release their owned operating system handles
    def close(self) -> None:
        raise TypeError("peer must provide handle cleanup")


# the real capacity monitor supplies admission and protected readiness bookkeeping
class PhaseBudget(Protocol):
    condition: Condition
    waiting_workloads: Mapping[tuple[str, int], int]

    # admission retains the production resource guards around real peer creation
    def admit_phase(
        self,
        manifest: Path,
        phase: str,
        launch: Callable[[], tuple[tuple[float, PeerProcess], int]],
        *,
        file_count: int,
    ) -> AbstractContextManager[tuple[float, PeerProcess]]:
        raise TypeError("capacity must provide phase admission")

    # phase exit announces the next work only after confirmed owned exit
    def phase_finished(self, manifest: Path, phase: str, succeeded: bool) -> None:
        raise TypeError("capacity must provide phase handoff")

    # abandoned group intents cannot hold unrelated admission opportunities
    def phase_cancel(self, manifest: Path) -> None:
        raise TypeError("capacity must provide intent cancellation")

    # resource accounting retains actual held process observations
    def track(self, process: PeerProcess, kind: str) -> None:
        raise TypeError("capacity must provide process tracking")

    # acknowledged peers leave the bounded startup population
    def attached(self, process: PeerProcess) -> None:
        raise TypeError("capacity must provide readiness accounting")

    # cleanup removes a peer only after its held exit is observed
    def untrack(self, process: PeerProcess, *, representative: bool) -> None:
        raise TypeError("capacity must provide process removal")


# scenario drivers use the real session through its finite process boundary
class SessionPort(Protocol):
    Capacity: PhaseBudget

    # real child phases provide all admission and lifecycle events
    def RunPhase(
        self,
        GroupName: str,
        PhaseName: str,
        GatePath: Path | None = None,
        Outcome: str = "success",
    ) -> None:
        raise TypeError("session must provide owned phase execution")

    # readiness acknowledgement establishes the controlled contention point
    def AwaitMarker(self, NameValue: str) -> None:
        raise TypeError("session must provide readiness waiting")

    # protected queue observations establish actual waiting requests
    def AwaitQueued(self, CountValue: int) -> None:
        raise TypeError("session must provide queue observations")
