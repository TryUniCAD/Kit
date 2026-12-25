# SPDX-License-Identifier: LicenseRef-PolyForm-Strict-1.0.0
# SPDX-FileCopyrightText: Copyright (c) 2026 Parashell, Odin Glynn-Martin
#
# This SPDX license identifier and copyright notice must not be
# removed, altered, or obscured. Doing so is a material breach of
# the PolyForm Strict License 1.0.0 and voids all licenses granted
# to you under it immediately and permanently.

from collections.abc import Iterable
from copy import deepcopy

from tools.Decoding.Structure.ValidateGraph import ReadIdent, ReadOwner, ReadRefs


# removing a feature must also remove every dependent to preserve graph validity
def PruneHistory(
    History: list[dict[str, object]], Removed: Iterable[str]
) -> list[dict[str, object]]:
    Excluded = set(Removed)
    while True:
        Expanded = Excluded | {
            ReadIdent(Record)
            for Record in History
            if ReadOwner(Record) in Excluded
            or any(Target in Excluded for Target in ReadRefs(Record))
        }
        if Expanded == Excluded:
            return deepcopy(
                [Record for Record in History if ReadIdent(Record) not in Excluded]
            )
        Excluded = Expanded
