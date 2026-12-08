# SPDX-License-Identifier: LicenseRef-PolyForm-Strict-1.0.0
# SPDX-FileCopyrightText: Copyright (c) 2026 Parashell, Odin Glynn-Martin
#
# This SPDX license identifier and copyright notice must not be
# removed, altered, or obscured. Doing so is a material breach of
# the PolyForm Strict License 1.0.0 and voids all licenses granted
# to you under it immediately and permanently.

from sqlite3 import Connection


# measurements distinguish cache savings from execution costs without guessing speedups
def StageReport(Ledger: Connection, Invocation: str) -> tuple[dict[str, object], ...]:
    return tuple(
        dict(
            zip(("stage", "calls", "cache_hits", "failures", "elapsed_seconds"), Record)
        )
        for Record in Ledger.execute(
            "SELECT stage, COUNT(*), SUM(cache_hit), SUM(status = 'error'), SUM(elapsed) FROM runs WHERE invocation = ? GROUP BY stage ORDER BY stage",
            (Invocation,),
        )
    )
