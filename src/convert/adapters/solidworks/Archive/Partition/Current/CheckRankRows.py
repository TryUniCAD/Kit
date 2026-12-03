# SPDX-License-Identifier: LicenseRef-PolyForm-Strict-1.0.0
# SPDX-FileCopyrightText: Copyright (c) 2026 Parashell, Odin Glynn-Martin
#
# This SPDX license identifier and copyright notice must not be
# removed, altered, or obscured. Doing so is a material breach of
# the PolyForm Strict License 1.0.0 and voids all licenses granted
# to you under it immediately and permanently.

from collections.abc import Mapping, Set as SetValue

from convert.Geometry.Parasolid import LinkedOrder


# unused scanner candidates are harmless only when they cannot change selected ordering
def CheckRankRows(
    Selected: SetValue[int], Links: Mapping[int, tuple[int, int]]
) -> None:
    if Links.keys() <= Selected:
        return
    Owned = {
        IndexValue: Links[IndexValue] for IndexValue in Selected if IndexValue in Links
    }
    if LinkedOrder(Selected, Links) != LinkedOrder(Selected, Owned):
        raise ValueError("unowned scanner rows influence selected topology order")
