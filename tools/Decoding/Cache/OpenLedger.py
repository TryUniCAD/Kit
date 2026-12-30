# SPDX-License-Identifier: LicenseRef-PolyForm-Strict-1.0.0
# SPDX-FileCopyrightText: Copyright (c) 2026 Parashell, Odin Glynn-Martin
#
# This SPDX license identifier and copyright notice must not be
# removed, altered, or obscured. Doing so is a material breach of
# the PolyForm Strict License 1.0.0 and voids all licenses granted
# to you under it immediately and permanently.

from pathlib import Path as FilePath
from sqlite3 import Connection, connect as SqlConnect


# transactional storage keeps artifacts and timing safe across interrupted concurrent runs
def OpenLedger(StorePath: FilePath) -> Connection:
    StorePath.parent.mkdir(parents=True, exist_ok=True)
    Ledger = SqlConnect(StorePath, timeout=30)
    _ = Ledger.execute(
        "CREATE TABLE IF NOT EXISTS artifacts (identity TEXT PRIMARY KEY, digest TEXT NOT NULL, payload BLOB NOT NULL)"
    )
    _ = Ledger.execute(
        "CREATE TABLE IF NOT EXISTS runs (identity TEXT NOT NULL, stage TEXT NOT NULL, cache_hit INTEGER NOT NULL, elapsed REAL NOT NULL, status TEXT NOT NULL)"
    )
    Columns = {Record[1] for Record in Ledger.execute("PRAGMA table_info(runs)")}
    if "invocation" not in Columns:
        _ = Ledger.execute("ALTER TABLE runs ADD COLUMN invocation TEXT")
    Ledger.commit()
    return Ledger
