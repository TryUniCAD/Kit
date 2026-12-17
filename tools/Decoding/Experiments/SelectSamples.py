# SPDX-License-Identifier: LicenseRef-PolyForm-Strict-1.0.0
# SPDX-FileCopyrightText: Copyright (c) 2026 Parashell, Odin Glynn-Martin
#
# This SPDX license identifier and copyright notice must not be
# removed, altered, or obscured. Doing so is a material breach of
# the PolyForm Strict License 1.0.0 and voids all licenses granted
# to you under it immediately and permanently.

from fractions import Fraction
from itertools import combinations

from tools.Decoding.Experiments.ExactValues import ExactValue
from tools.Decoding.Experiments.Identities import KIdentity, SortIdentities
from tools.Decoding.Experiments.PrepareSelect import PrepareSelect


# disagreement directs limited experiments toward unresolved hypothesis pairs
def SelectSamples(Request: dict[str, object]) -> dict[str, object]:
    Survivors, Remaining = PrepareSelect(Request)
    Limit = Request.get("limit", 1)
    Budget = ExactValue(Request.get("budget", "1"))
    if type(Limit) is not int or Limit < 0 or Budget < 0:
        raise ValueError("invalid selection budget")
    Pairs = list(combinations(Survivors, 2))
    Selected: list[dict[str, object]] = []
    while Remaining and len(Selected) < Limit:
        Ranked: list[tuple[int, KIdentity, Fraction]] = []
        for Ident, Expense in Remaining:
            Score = sum(
                First["predictions"][Ident] != Second["predictions"][Ident]
                for First, Second in Pairs
            )
            if Expense <= Budget and Score:
                Ranked.append((-Score, Ident, Expense))
        if not Ranked:
            break
        Negative = min(RankRow[0] for RankRow in Ranked)
        Ident = SortIdentities(
            [RankRow[1] for RankRow in Ranked if RankRow[0] == Negative]
        )[0]
        Expense = next(
            RankRow[2]
            for RankRow in Ranked
            if RankRow[0] == Negative and (RankRow[1] is Ident or RankRow[1] == Ident)
        )
        Selected.append(
            {"id": Ident, "disagreement_pairs": -Negative, "cost": str(Expense)}
        )
        Budget -= Expense
        Remaining.remove((Ident, Expense))
    return {
        "selected": Selected,
        "survivors": SortIdentities([Entry["id"] for Entry in Survivors]),
        "remaining_budget": str(Budget),
    }
