# SPDX-License-Identifier: LicenseRef-PolyForm-Strict-1.0.0
# SPDX-FileCopyrightText: Copyright (c) 2026 Parashell, Odin Glynn-Martin
#
# This SPDX license identifier and copyright notice must not be
# removed, altered, or obscured. Doing so is a material breach of
# the PolyForm Strict License 1.0.0 and voids all licenses granted
# to you under it immediately and permanently.


# storage shapes constrain the search without overriding richer relational evidence
def MatchChoices(LeftGraph, RightGraph):
    return {
        Ident: sorted(
            Target
            for Target, Entry in RightGraph.items()
            if (Record["class"], Record["size"]) == (Entry["class"], Entry["size"])
        )
        for Ident, Record in LeftGraph.items()
    }
