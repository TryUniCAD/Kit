# SPDX-License-Identifier: LicenseRef-PolyForm-Strict-1.0.0
# SPDX-FileCopyrightText: Copyright (c) 2026 Parashell, Odin Glynn-Martin
#
# This SPDX license identifier and copyright notice must not be
# removed, altered, or obscured. Doing so is a material breach of
# the PolyForm Strict License 1.0.0 and voids all licenses granted
# to you under it immediately and permanently.

from collections.abc import Callable
from hashlib import sha256 as ShaDigest
from pathlib import Path as FilePath
from time import perf_counter as PerfCounter
from uuid import uuid4 as NewIdentity

from tools.Decoding.Cache.OpenLedger import OpenLedger
from tools.Decoding.Cache.StageKey import StageKey
from tools.Decoding.Cache.StageReport import StageReport
from tools.Decoding.Cache.StageSpec import StageSpec


# shared evidence storage avoids recomputing deterministic stages while preserving failure visibility
class StageStore:

    # explicit lifetime avoids leaking database handles during repeated research runs
    def __init__(Instance, StorePath: FilePath):
        Instance.Ledger = OpenLedger(StorePath)
        Instance.Invocation = str(NewIdentity())

    # callers can release locks before replacing temporary research directories
    def CloseStore(Instance) -> None:
        Instance.Ledger.close()

    # public measurements make cache effectiveness inspectable by the scheduler
    def ReadReport(Instance) -> tuple[dict[str, object], ...]:
        return StageReport(Instance.Ledger, Instance.Invocation)

    # verified bytes alone may bypass an expensive deterministic stage
    def RunStage(
        Instance,
        StageInfo: StageSpec,
        Compute: Callable[[], bytes],
        *,
        IsCacheable: bool = True,
    ) -> bytes:
        Identity = StageKey(StageInfo)
        StartTime = PerfCounter()
        IsCacheHit = False
        StatusText = "error"
        try:
            Cached = (
                Instance.Ledger.execute(
                    "SELECT digest, payload FROM artifacts WHERE identity = ?",
                    (Identity,),
                ).fetchone()
                if IsCacheable
                else None
            )
            if Cached is not None and ShaDigest(Cached[1]).hexdigest() == Cached[0]:
                IsCacheHit = True
                StatusText = "ok"
                return Cached[1]
            if Cached is not None:
                with Instance.Ledger:
                    Instance.Ledger.execute(
                        "DELETE FROM artifacts WHERE identity = ?", (Identity,)
                    )
            Payload = Compute()
            if not isinstance(Payload, bytes):
                raise TypeError("stage output must be bytes")
            if IsCacheable:
                with Instance.Ledger:
                    Instance.Ledger.execute(
                        "INSERT OR REPLACE INTO artifacts VALUES (?, ?, ?)",
                        (Identity, ShaDigest(Payload).hexdigest(), Payload),
                    )
            StatusText = "ok"
            return Payload
        finally:
            with Instance.Ledger:
                Instance.Ledger.execute(
                    "INSERT INTO runs (identity, stage, cache_hit, elapsed, status, invocation) VALUES (?, ?, ?, ?, ?, ?)",
                    (
                        Identity,
                        StageInfo.StageName,
                        int(IsCacheHit),
                        PerfCounter() - StartTime,
                        StatusText,
                        Instance.Invocation,
                    ),
                )
