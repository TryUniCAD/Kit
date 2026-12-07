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
    if Operation == "align":
        Result = AlignGraphs(
            Request["left"], Request["right"], Request.get("max_states", 100000)
        )
    else:
        Methods = {
            "select": SelectSamples,
            "formulas": SearchFormulas,
            "prioritize": RankFeatures,
        }
        Result = Methods[Operation](Request)
    return (
        JsonEncode(Result, sort_keys=True, indent=2, allow_nan=False) + "\n"
    ).encode()
