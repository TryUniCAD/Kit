# SPDX-License-Identifier: LicenseRef-PolyForm-Strict-1.0.0
# SPDX-FileCopyrightText: Copyright (c) 2026 Parashell, Odin Glynn-Martin
#
# This SPDX license identifier and copyright notice must not be
# removed, altered, or obscured. Doing so is a material breach of
# the PolyForm Strict License 1.0.0 and voids all licenses granted
# to you under it immediately and permanently.

from json import dumps as JsonEncode

from tools.Decoding.Experiments.RankFeatures import RankFeatures
from tools.Decoding.Experiments.SearchFormulas import SearchFormulas
from tools.Decoding.Experiments.SelectSamples import SelectSamples
from tools.Decoding.Structure.AlignGraphs import AlignGraphs


# one deterministic boundary lets cached evidence use the same validated research algorithms
def RunEvidence(Request: dict[str, object]) -> bytes:
    Operation = Request["operation"]
    Result: object
    if Operation == "align":
        MaxStates = Request.get("max_states", 100000)
        if type(MaxStates) is not int:
            raise ValueError("max states must be positive")
        Result = AlignGraphs(Request["left"], Request["right"], MaxStates)
    elif Operation == "select":
        Result = SelectSamples(Request)
    elif Operation == "formulas":
        Result = SearchFormulas(Request)
    elif Operation == "prioritize":
        Result = RankFeatures(Request)
    else:
        raise KeyError(Operation)
    return (
        JsonEncode(Result, sort_keys=True, indent=2, allow_nan=False) + "\n"
    ).encode()
