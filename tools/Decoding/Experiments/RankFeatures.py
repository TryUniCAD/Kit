# SPDX-License-Identifier: LicenseRef-PolyForm-Strict-1.0.0
# SPDX-FileCopyrightText: Copyright (c) 2026 Parashell, Odin Glynn-Martin
#
# This SPDX license identifier and copyright notice must not be
# removed, altered, or obscured. Doing so is a material breach of
# the PolyForm Strict License 1.0.0 and voids all licenses granted
# to you under it immediately and permanently.

from tools.Decoding.Experiments.ExactValues import ExactValue
from tools.Decoding.Experiments.FeatureGraph import FeatureGraph


# downstream benefit makes shared prerequisites visible in corpus planning
def RankFeatures(Request):
    Features, Closure, Completed = FeatureGraph(Request)
    Documents = Request["documents"]
    Idents = [Entry["id"] for Entry in Documents]
    if len(set(Idents)) != len(Idents):
        raise ValueError("duplicate document identity")
    Needed = []
    for Entry in Documents:
        Requires = set(Entry["requires"])
        Weight = ExactValue(Entry["weight"])
        if not Requires <= Features.keys() or Weight < 0:
            raise ValueError("unknown document requirement or negative weight")
        Missing = (
            set().union(*(Closure[FieldName] for FieldName in Requires)) - Completed
        )
        Needed.append((Entry["id"], Missing, Weight))
    Ranked = []
    for FieldName, Entry in Features.items():
        if FieldName in Completed or not set(Entry["dependencies"]) <= Completed:
            continue
        Unlocked = sorted(
            Ident for Ident, Missing, Weight in Needed if FieldName in Missing
        )
        Benefit = sum(
            (Weight for Ident, Missing, Weight in Needed if FieldName in Missing),
            ExactValue(0),
        )
        Score = Benefit / ExactValue(Entry["cost"])
        Ranked.append(
            (-Score, Entry.get("open_flags", 0), FieldName, Benefit, Unlocked)
        )
    return {
        "ranked": [
            {
                "id": FieldName,
                "score": str(-Negative),
                "weighted_documents": str(Benefit),
                "documents": Unlocked,
            }
            for Negative, Flags, FieldName, Benefit, Unlocked in sorted(Ranked)
        ]
    }
