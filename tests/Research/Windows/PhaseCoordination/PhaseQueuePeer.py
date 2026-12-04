# SPDX-License-Identifier: MIT
# SPDX-FileCopyrightText: Copyright (c) 2026 Odin Glynn-Martin, Stephen Harcourt, James Harcourt
from os import getpid as GetPid
from pathlib import Path as FilePath
from sys import argv as Arguments
from time import monotonic as ClockTime, sleep as PausePeer


# a disposable acknowledged peer supplies real process readiness and exit
def RunPeer() -> int:
    ReadyPath = FilePath.cwd() / FilePath(Arguments[1]).name
    MarkerPath = ReadyPath.with_suffix(".tmp")
    _ = MarkerPath.write_text(str(GetPid()), encoding="ascii")
    _ = MarkerPath.replace(ReadyPath)
    GatePath = FilePath.cwd() / FilePath(Arguments[2]).name if Arguments[2] else None
    Deadline = ClockTime() + 20
    while GatePath is not None and not GatePath.exists():
        if ClockTime() >= Deadline:
            raise TimeoutError("phase peer gate did not open")
        PausePeer(0.01)
    GroupName, PhaseName = ReadyPath.stem.rsplit("-", 1)
    Baseline = ReadyPath.with_name(GroupName + ".baseline")
    Outcome = Arguments[3]
    if PhaseName == "first":
        _ = Baseline.write_text(str(GetPid()), encoding="ascii")
    elif Outcome == "changed":
        _ = Baseline.write_text("changed", encoding="ascii")
    else:
        assert Baseline.read_text(encoding="ascii").isdigit()
    return 0 if Outcome == "success" else 3


if __name__ == "__main__":
    raise SystemExit(RunPeer())
