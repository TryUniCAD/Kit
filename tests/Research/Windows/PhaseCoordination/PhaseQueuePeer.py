# SPDX-License-Identifier: MIT
# SPDX-FileCopyrightText: Copyright (c) 2026 Odin Glynn-Martin, Stephen Harcourt, James Harcourt
from os import getpid as GetPid
from pathlib import Path as FilePath
from sys import argv as Arguments
from time import monotonic as ClockTime, sleep as PausePeer


# a disposable acknowledged peer supplies real process readiness and exit
def RunPeer() -> None:
    ReadyPath = FilePath(Arguments[1])
    _ = ReadyPath.write_text(str(GetPid()), encoding="ascii")
    GatePath = FilePath(Arguments[2]) if Arguments[2] else None
    Deadline = ClockTime() + 20
    while GatePath is not None and not GatePath.exists():
        if ClockTime() >= Deadline:
            raise TimeoutError("phase peer gate did not open")
        PausePeer(0.01)


if __name__ == "__main__":
    RunPeer()
