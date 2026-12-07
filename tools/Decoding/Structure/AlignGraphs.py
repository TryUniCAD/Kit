# SPDX-License-Identifier: LicenseRef-PolyForm-Strict-1.0.0
# SPDX-FileCopyrightText: Copyright (c) 2026 Parashell, Odin Glynn-Martin
#
# This SPDX license identifier and copyright notice must not be
# removed, altered, or obscured. Doing so is a material breach of
# the PolyForm Strict License 1.0.0 and voids all licenses granted
# to you under it immediately and permanently.

from tools.Decoding.Structure.ValidateGraph import ValidateGraph
from tools.Decoding.Structure.GraphColors import GraphColors
from tools.Decoding.Structure.ScoreMapping import ScoreMapping
from tools.Decoding.Structure.MapSearch import MapSearch
from tools.Decoding.Structure.MatchChoices import MatchChoices


# exhaustive bounded search exposes ambiguity instead of choosing arbitrary object identities
def AlignGraphs(LeftRecords, RightRecords, MaxStates=100000):
    if type(MaxStates) is not int or MaxStates < 1:
        raise ValueError("max states must be positive")
    LeftGraph = ValidateGraph(LeftRecords)
    RightGraph = ValidateGraph(RightRecords)
    for Record in [*LeftRecords, *RightRecords]:
        if (
            not isinstance(Record.get("class"), str)
            or type(Record.get("size")) is not int
            or Record["size"] < 0
        ):
            raise ValueError(
                "alignment requires class strings and nonnegative integer sizes"
            )
    LeftColors = GraphColors(LeftGraph)
    RightColors = GraphColors(RightGraph)
    Choices = MatchChoices(LeftGraph, RightGraph)
    Order = sorted(LeftGraph)
    Search = MapSearch(Order, Choices, MaxStates)
    BestScore = (-1, -1)
    Possible = {Ident: set() for Ident in Order}
    RightUsed = set()
    for Mapping in Search:
        Score = ScoreMapping(LeftGraph, RightGraph, Mapping, LeftColors, RightColors)
        if Score > BestScore:
            RightUsed = set(Mapping.values())
            BestScore = Score
            Possible = {Ident: {Mapping.get(Ident)} for Ident in Order}
        elif Score == BestScore:
            RightUsed.update(Mapping.values())
            for Ident in Order:
                Possible[Ident].add(Mapping.get(Ident))
    Complete = Search.Complete
    Matches = {
        Ident: next(iter(Values))
        for Ident, Values in Possible.items()
        if Complete and len(Values) == 1 and None not in Values
    }
    return {
        "matches": Matches,
        "ambiguous": {
            Ident: sorted(Value for Value in Values if Value is not None)
            for Ident, Values in Possible.items()
            if Complete and len(Values) > 1
        },
        "unmatched_left": [
            Ident for Ident, Values in Possible.items() if Complete and Values == {None}
        ],
        "unmatched_right": sorted(set(RightGraph) - RightUsed) if Complete else [],
        "complete": Complete,
        "states": Search.States,
        "score": list(BestScore) if BestScore[0] >= 0 else None,
    }
