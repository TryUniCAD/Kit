# SPDX-License-Identifier: LicenseRef-PolyForm-Strict-1.0.0
# SPDX-FileCopyrightText: Copyright (c) 2026 Parashell, Odin Glynn-Martin
#
# This SPDX license identifier and copyright notice must not be
# removed, altered, or obscured. Doing so is a material breach of
# the PolyForm Strict License 1.0.0 and voids all licenses granted
# to you under it immediately and permanently.

from typing import TypedDict

from tools.Decoding.Structure.ValidateGraph import ValidateGraph
from tools.Decoding.Structure.GraphColors import GraphColors
from tools.Decoding.Structure.ScoreMapping import ScoreMapping
from tools.Decoding.Structure.MapSearch import MapSearch
from tools.Decoding.Structure.MatchChoices import MatchChoices, ReadShape


# the result records whether the bounded graph search completed
class AlignResult(TypedDict):
    matches: dict[str, str]
    ambiguous: dict[str, list[str]]
    unmatched_left: list[str]
    unmatched_right: list[str]
    complete: bool
    states: int
    score: list[int] | None


# exhaustive bounded search exposes ambiguity instead of choosing arbitrary object identities
def AlignGraphs(
    LeftRecords: object, RightRecords: object, MaxStates: int = 100000
) -> AlignResult:
    if type(MaxStates) is not int or MaxStates < 1:
        raise ValueError("max states must be positive")
    LeftGraph = ValidateGraph(LeftRecords)
    RightGraph = ValidateGraph(RightRecords)
    for Record in [*LeftGraph.values(), *RightGraph.values()]:
        _ = ReadShape(Record)
    LeftColors = GraphColors(LeftGraph)
    RightColors = GraphColors(RightGraph)
    Choices = MatchChoices(LeftGraph, RightGraph)
    Order = sorted(LeftGraph)
    Search = MapSearch(Order, Choices, MaxStates)
    BestScore = (-1, -1)
    Possible: dict[str, set[str | None]] = {Ident: set() for Ident in Order}
    for Mapping in Search:
        Score = ScoreMapping(LeftGraph, RightGraph, Mapping, LeftColors, RightColors)
        if Score > BestScore:
            BestScore = Score
            Possible = {Ident: {Mapping.get(Ident)} for Ident in Order}
        elif Score == BestScore:
            for Ident in Order:
                Possible[Ident].add(Mapping.get(Ident))
    RightUsed = {
        Value for Values in Possible.values() for Value in Values if Value is not None
    }
    Complete = Search.Complete
    Matches = BuildMatches(Possible, Complete)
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


# only unambiguous complete mappings can become asserted matches
def BuildMatches(
    Possible: dict[str, set[str | None]], Complete: bool
) -> dict[str, str]:
    Matches: dict[str, str] = {}
    for Ident, Values in Possible.items():
        if Complete and len(Values) == 1:
            Target = next(iter(Values))
            if Target is not None:
                Matches[Ident] = Target
    return Matches
