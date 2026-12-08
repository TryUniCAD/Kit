# SPDX-License-Identifier: LicenseRef-PolyForm-Strict-1.0.0
# SPDX-FileCopyrightText: Copyright (c) 2026 Parashell, Odin Glynn-Martin
#
# This SPDX license identifier and copyright notice must not be
# removed, altered, or obscured. Doing so is a material breach of
# the PolyForm Strict License 1.0.0 and voids all licenses granted
# to you under it immediately and permanently.

from tools.Decoding.Structure.PruneHistory import PruneHistory
from tools.Decoding.Structure.ParamCandidates import ParamCandidates


# repeated deletion and parameter passes establish minimality under the declared operations
def MinimizeRun(Current, Changes, Session):
    Width = max(1, len(Current) // 2)
    while not Session.Exhausted:
        Reduced = False
        for Start in range(0, len(Current), Width):
            Removed = {Record["id"] for Record in Current[Start : Start + Width]}
            Candidate = PruneHistory(Current, Removed)
            if Session.IsFailure(Candidate):
                Current = Candidate
                Reduced = True
                break
        if Reduced:
            Width = max(1, len(Current) // 2)
            continue
        if Session.Exhausted:
            break
        if Width > 1:
            Width = max(1, Width // 2)
            continue
        for Candidate in ParamCandidates(Current, Changes):
            if Session.IsFailure(Candidate):
                Current = Candidate
                Reduced = True
                break
        if not Reduced:
            break
        Width = max(1, len(Current) // 2)
    return Current
