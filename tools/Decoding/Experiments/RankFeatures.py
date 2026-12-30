# SPDX-License-Identifier: LicenseRef-PolyForm-Strict-1.0.0
# SPDX-FileCopyrightText: Copyright (c) 2026 Parashell, Odin Glynn-Martin
#
# This SPDX license identifier and copyright notice must not be
# removed, altered, or obscured. Doing so is a material breach of
# the PolyForm Strict License 1.0.0 and voids all licenses granted
# to you under it immediately and permanently.

from fractions import Fraction

from tools.Decoding.Experiments.ExactValues import ExactValue
from tools.Decoding.Experiments.FeatureGraph import FeatureGraph
from tools.Decoding.Experiments.Identities import (
    KIdentity,
    ReadIdentity,
    SortIdentities,
)
from tools.Decoding.Experiments.ReadJson import ReadArray, ReadObject

# ranked records retain exact benefit and the documents it affects
KRank = tuple[Fraction, int, KIdentity, Fraction, list[KIdentity]]


# downstream benefit makes shared prerequisites visible in corpus planning
def RankFeatures(Request: dict[str, object]) -> dict[str, object]:
    Features, Closure, Completed = FeatureGraph(Request)
    Documents = [ReadObject(Value) for Value in ReadArray(Request["documents"])]
    Idents = [ReadIdentity(Entry["id"]) for Entry in Documents]
    if len(set(Idents)) != len(Idents):
        raise ValueError("duplicate document identity")
    Needed: list[tuple[KIdentity, set[KIdentity], Fraction]] = []
    for Entry in Documents:
        Requires = {ReadIdentity(Value) for Value in ReadArray(Entry["requires"])}
        Weight = ExactValue(Entry["weight"])
        if not Requires <= Features.keys() or Weight < 0:
            raise ValueError("unknown document requirement or negative weight")
        Missing: set[KIdentity] = set()
        for FieldName in Requires:
            Missing.update(Closure[FieldName])
        Missing.difference_update(Completed)
        Needed.append((ReadIdentity(Entry["id"]), Missing, Weight))
    Ranked: list[KRank] = []
    for FieldName, FeatureData in Features.items():
        if FieldName in Completed or not set(FeatureData["dependencies"]) <= Completed:
            continue
        Unlocked = SortIdentities(
            [Ident for Ident, Missing, _ in Needed if FieldName in Missing]
        )
        Benefit = sum(
            (Weight for _, Missing, Weight in Needed if FieldName in Missing),
            Fraction(0),
        )
        Score = Benefit / FeatureData["cost"]
        Ranked.append((-Score, FeatureData["open_flags"], FieldName, Benefit, Unlocked))
    return {
        "ranked": [
            {
                "id": FieldName,
                "score": str(-Negative),
                "weighted_documents": str(Benefit),
                "documents": Unlocked,
            }
            for Negative, _, FieldName, Benefit, Unlocked in SortRanks(Ranked)
        ]
    }


# tie groups retain native identity ordering without comparing unrelated scores
def SortRanks(Ranked: list[KRank]) -> list[KRank]:
    Ordered: list[KRank] = []
    for Score, Flags in sorted({(Entry[0], Entry[1]) for Entry in Ranked}):
        Group = [Entry for Entry in Ranked if Entry[0] == Score and Entry[1] == Flags]
        for Ident in SortIdentities([Entry[2] for Entry in Group]):
            Ordered.extend(
                Entry for Entry in Group if Entry[2] is Ident or Entry[2] == Ident
            )
    return Ordered
