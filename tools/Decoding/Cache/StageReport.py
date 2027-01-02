# SPDX-License-Identifier: LicenseRef-PolyForm-Strict-1.0.0
# SPDX-FileCopyrightText: Copyright (c) 2026 Parashell, Odin Glynn-Martin
#
# This SPDX license identifier and copyright notice must not be
# removed, altered, or obscured. Doing so is a material breach of
# the PolyForm Strict License 1.0.0 and voids all licenses granted
# to you under it immediately and permanently.

from sqlite3 import Connection
from typing import TypedDict, cast as CastValue


# structured reports expose accounting values without weakening their types
class ReportRow(TypedDict):
    stage: str
    calls: int
    cache_hits: int
    failures: int
    elapsed_seconds: float


# measurements distinguish cache savings from execution costs without guessing speedups
def StageReport(Ledger: Connection, Invocation: str) -> tuple[ReportRow, ...]:
    Reports: list[ReportRow] = []
    for RowValue in Ledger.execute(
        "SELECT stage, COUNT(*), SUM(cache_hit), SUM(status = 'error'), SUM(elapsed) FROM runs WHERE invocation = ? GROUP BY stage ORDER BY stage",
        (Invocation,),
    ):
        StageName, Calls, CacheHits, Failures, Elapsed = CastValue(
            tuple[object, object, object, object, object], RowValue
        )
        if (
            not isinstance(StageName, str)
            or not all(isinstance(Value, int) for Value in (Calls, CacheHits, Failures))
            or not isinstance(Elapsed, (int, float))
        ):
            raise ValueError("invalid stage report row")
        Reports.append(
            {
                "stage": StageName,
                "calls": CastValue(int, Calls),
                "cache_hits": CastValue(int, CacheHits),
                "failures": CastValue(int, Failures),
                "elapsed_seconds": float(Elapsed),
            }
        )
    return tuple(Reports)
