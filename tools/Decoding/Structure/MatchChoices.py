# SPDX-License-Identifier: LicenseRef-PolyForm-Strict-1.0.0
# SPDX-FileCopyrightText: Copyright (c) 2026 Parashell, Odin Glynn-Martin
#
# This SPDX license identifier and copyright notice must not be
# removed, altered, or obscured. Doing so is a material breach of
# the PolyForm Strict License 1.0.0 and voids all licenses granted
# to you under it immediately and permanently.


# storage shapes constrain the search without overriding richer relational evidence
def MatchChoices(
    LeftGraph: dict[str, dict[str, object]], RightGraph: dict[str, dict[str, object]]
) -> dict[str, list[str]]:
    ByShape: dict[tuple[str, int], list[str]] = {}
    for Target, Entry in RightGraph.items():
        Shape = ReadShape(Entry)
        ByShape.setdefault(Shape, []).append(Target)
    return {
        Ident: sorted(ByShape.get(ReadShape(Record), []))
        for Ident, Record in LeftGraph.items()
    }


# validated shapes ensure untrusted records cannot supply unhashable lookup keys
def ReadShape(Record: dict[str, object]) -> tuple[str, int]:
    ClassName = Record.get("class")
    SizeValue = Record.get("size")
    if not isinstance(ClassName, str) or type(SizeValue) is not int or SizeValue < 0:
        raise ValueError(
            "alignment requires class strings and nonnegative integer sizes"
        )
    return ClassName, SizeValue
