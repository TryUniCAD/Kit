# SPDX-License-Identifier: LicenseRef-PolyForm-Strict-1.0.0
# SPDX-FileCopyrightText: Copyright (c) 2026 Parashell, Odin Glynn-Martin
#
# This SPDX license identifier and copyright notice must not be
# removed, altered, or obscured. Doing so is a material breach of
# the PolyForm Strict License 1.0.0 and voids all licenses granted
# to you under it immediately and permanently.

from itertools import combinations


# independent variation prevents coupled inputs from masquerading as explanatory formulas
def HasVariation(Formula, Training):
    if len(Formula["inputs"]) == 1:
        return len({Sample[1][Formula["inputs"][0]] for Sample in Training}) >= 3
    Points = [
        (Sample[1][Formula["inputs"][0]], Sample[1][Formula["inputs"][1]])
        for Sample in Training
    ]
    for First, Second, Third in combinations(Points, 3):
        if (Second[0] - First[0]) * (Third[1] - First[1]) != (Third[0] - First[0]) * (
            Second[1] - First[1]
        ):
            return True
    return False
