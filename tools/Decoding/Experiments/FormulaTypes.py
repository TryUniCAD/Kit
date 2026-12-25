# SPDX-License-Identifier: LicenseRef-PolyForm-Strict-1.0.0
# SPDX-FileCopyrightText: Copyright (c) 2026 Parashell, Odin Glynn-Martin
#
# This SPDX license identifier and copyright notice must not be
# removed, altered, or obscured. Doing so is a material breach of
# the PolyForm Strict License 1.0.0 and voids all licenses granted
# to you under it immediately and permanently.

from collections.abc import Hashable
from fractions import Fraction
from typing import NotRequired, TypedDict

# formula shapes preserve the declared grammar while keeping optional coefficients explicit
KFormula = TypedDict(
    "KFormula",
    {
        "kind": str,
        "inputs": list[str],
        "scale": NotRequired[str],
        "offset": NotRequired[str],
    },
)

# exact samples retain their identity and units independent numeric values
KSample = tuple[Hashable, dict[str, Fraction], Fraction]


# search results distinguish examined hypotheses from an exhausted budget
class SearchResult(TypedDict):
    accepted: list[KFormula]
    tested: int
    rejected: int
    budget_exhausted: bool
