# SPDX-License-Identifier: LicenseRef-PolyForm-Strict-1.0.0
# SPDX-FileCopyrightText: Copyright (c) 2026 Parashell, Odin Glynn-Martin
#
# This SPDX license identifier and copyright notice must not be
# removed, altered, or obscured. Doing so is a material breach of
# the PolyForm Strict License 1.0.0 and voids all licenses granted
# to you under it immediately and permanently.

from collections import Counter


# structural evidence must distinguish objects sharing the same storage shape
def ScoreMapping(LeftGraph, RightGraph, Mapping, LeftColors, RightColors):
    Score = 0
    for Ident, Target in Mapping.items():
        First = LeftGraph[Ident]
        Second = RightGraph[Target]
        Owner = First.get("owner")
        if Owner in Mapping and Mapping[Owner] == Second.get("owner"):
            Score += 1
        elif Owner is None and Second.get("owner") is None:
            Score += 1
        Refers = Counter(
            Mapping[Value] for Value in First.get("refs", []) if Value in Mapping
        )
        Score += sum((Refers & Counter(Second.get("refs", []))).values())
        Score += int(LeftColors[Ident] == RightColors[Target])
    return len(Mapping), Score
