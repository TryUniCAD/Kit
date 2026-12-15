# SPDX-License-Identifier: LicenseRef-PolyForm-Strict-1.0.0
# SPDX-FileCopyrightText: Copyright (c) 2026 Parashell, Odin Glynn-Martin
#
# This SPDX license identifier and copyright notice must not be
# removed, altered, or obscured. Doing so is a material breach of
# the PolyForm Strict License 1.0.0 and voids all licenses granted
# to you under it immediately and permanently.

from collections import Counter


from tools.Decoding.Structure.ValidateGraph import ReadOwner, ReadRefs


# structural evidence must distinguish objects sharing the same storage shape
def ScoreMapping(
    LeftGraph: dict[str, dict[str, object]],
    RightGraph: dict[str, dict[str, object]],
    Mapping: dict[str, str],
    LeftColors: dict[str, str],
    RightColors: dict[str, str],
) -> tuple[int, int]:
    Score = 0
    for Ident, Target in Mapping.items():
        First = LeftGraph[Ident]
        Second = RightGraph[Target]
        Owner = ReadOwner(First)
        OtherOwner = ReadOwner(Second)
        if Owner is not None and Owner in Mapping and Mapping[Owner] == OtherOwner:
            Score += 1
        elif Owner is None and OtherOwner is None:
            Score += 1
        Refers = Counter(
            Mapping[Value] for Value in ReadRefs(First) if Value in Mapping
        )
        Score += sum((Refers & Counter(ReadRefs(Second))).values())
        Score += int(LeftColors[Ident] == RightColors[Target])
    return len(Mapping), Score
