# SPDX-License-Identifier: LicenseRef-PolyForm-Strict-1.0.0
# SPDX-FileCopyrightText: Copyright (c) 2026 Parashell, Odin Glynn-Martin
#
# This SPDX license identifier and copyright notice must not be
# removed, altered, or obscured. Doing so is a material breach of
# the PolyForm Strict License 1.0.0 and voids all licenses granted
# to you under it immediately and permanently.

from copy import deepcopy


# removing a feature must also remove every dependent to preserve graph validity
def PruneHistory(History, Removed):
    Excluded = set(Removed)
    while True:
        Expanded = Excluded | {
            Record["id"]
            for Record in History
            if Record.get("owner") in Excluded
            or any(Target in Excluded for Target in Record.get("refs", []))
        }
        if Expanded == Excluded:
            return deepcopy(
                [Record for Record in History if Record["id"] not in Excluded]
            )
        Excluded = Expanded
