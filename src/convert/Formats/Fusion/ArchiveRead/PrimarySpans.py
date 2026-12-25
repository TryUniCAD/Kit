# SPDX-License-Identifier: LicenseRef-PolyForm-Strict-1.0.0
# SPDX-FileCopyrightText: Copyright (c) 2026 Parashell, Odin Glynn-Martin
#
# This SPDX license identifier and copyright notice must not be
# removed, altered, or obscured. Doing so is a material breach of
# the PolyForm Strict License 1.0.0 and voids all licenses granted
# to you under it immediately and permanently.

from convert.Formats.Fusion.ArchiveRead.RecordIndex import RecordIndex
from convert.Formats.Fusion.RecordSpan import RecordSpan


# legacy tuple callers retain ownership rules while document readers reuse their index
def PrimarySpans(Spans: tuple[RecordSpan, ...]) -> dict[int, RecordSpan]:
    if isinstance(Spans, RecordIndex):
        return Spans.Primary
    return {Entry.ObjectId: Entry for Entry in Spans if Entry.IsPrimary}
