# SPDX-License-Identifier: LicenseRef-PolyForm-Strict-1.0.0
# SPDX-FileCopyrightText: Copyright (c) 2026 Parashell, Odin Glynn-Martin
#
# This SPDX license identifier and copyright notice must not be
# removed, altered, or obscured. Doing so is a material breach of
# the PolyForm Strict License 1.0.0 and voids all licenses granted
# to you under it immediately and permanently.

from collections.abc import Callable
from hashlib import sha256 as ShaDigest
from time import perf_counter as PerfCounter

from sqlite3 import Connection as DbConnection

from tools.Decoding.Cache.StageKey import StageKey
from tools.Decoding.Cache.StageSpec import StageSpec


# one transaction backed stage retains cache and run accounting on every outcome
def RunStored(
    Ledger: DbConnection,
    Invocation: str,
    StageInfo: StageSpec,
    Compute: Callable[[], object],
    IsCacheable: bool,
) -> bytes:
    Identity = StageKey(StageInfo)
    StartTime = PerfCounter()
    IsCacheHit = False
    StatusText = "error"
    try:
        Cached = (
            Ledger.execute(
                "SELECT digest, payload FROM artifacts WHERE identity = ?",
                (Identity,),
            ).fetchone()
            if IsCacheable
            else None
        )
        CachedPayload: object = Cached[1] if Cached is not None else None
        if (
            Cached is not None
            and isinstance(CachedPayload, bytes)
            and ShaDigest(CachedPayload).hexdigest() == Cached[0]
        ):
            IsCacheHit = True
            StatusText = "ok"
            return CachedPayload
        if Cached is not None:
            with Ledger:
                _ = Ledger.execute(
                    "DELETE FROM artifacts WHERE identity = ?", (Identity,)
                )
        Payload = Compute()
        if not isinstance(Payload, bytes):
            raise TypeError("stage output must be bytes")
        if IsCacheable:
            with Ledger:
                _ = Ledger.execute(
                    "INSERT OR REPLACE INTO artifacts VALUES (?, ?, ?)",
                    (Identity, ShaDigest(Payload).hexdigest(), Payload),
                )
        StatusText = "ok"
        return Payload
    finally:
        with Ledger:
            _ = Ledger.execute(
                "INSERT INTO runs (identity, stage, cache_hit, elapsed, status, invocation) VALUES (?, ?, ?, ?, ?, ?)",
                (
                    Identity,
                    StageInfo.StageName,
                    int(IsCacheHit),
                    PerfCounter() - StartTime,
                    StatusText,
                    Invocation,
                ),
            )
