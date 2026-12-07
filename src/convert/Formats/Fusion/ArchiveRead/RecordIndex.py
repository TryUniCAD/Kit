# SPDX-License-Identifier: LicenseRef-PolyForm-Strict-1.0.0
# SPDX-FileCopyrightText: Copyright (c) 2026 Parashell, Odin Glynn-Martin
#
# This SPDX license identifier and copyright notice must not be
# removed, altered, or obscured. Doing so is a material breach of
# the PolyForm Strict License 1.0.0 and voids all licenses granted
# to you under it immediately and permanently.

from convert.Formats.Fusion.RecordSpan import RecordSpan


# document consumers need reusable ownership without changing ordered record semantics
class RecordIndex(tuple[RecordSpan, ...]):
    Primary: dict[int, RecordSpan]

    # each document owns its index so independent reads cannot reuse stale records
    def __new__(ClassType, Spans: tuple[RecordSpan, ...]) -> "RecordIndex":
        Result = super().__new__(ClassType, Spans)
        Result.Primary = {Entry.ObjectId: Entry for Entry in Result if Entry.IsPrimary}
        return Result
