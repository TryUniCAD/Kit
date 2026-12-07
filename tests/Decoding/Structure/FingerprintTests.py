# SPDX-License-Identifier: LicenseRef-PolyForm-Strict-1.0.0
# SPDX-FileCopyrightText: Copyright (c) 2026 Parashell, Odin Glynn-Martin
#
# This SPDX license identifier and copyright notice must not be
# removed, altered, or obscured. Doing so is a material breach of
# the PolyForm Strict License 1.0.0 and voids all licenses granted
# to you under it immediately and permanently.

from tools.Decoding.Structure.GraphColors import GraphColors
from tools.Decoding.Structure.AlignGraphs import AlignGraphs

from unittest.mock import MagicMock


# long chains verify bounded scans and identity independent graph fingerprints
def TestColorScans():
    Records = {
        str(Index): {
            "class": "pad",
            "size": 8,
            "refs": [str(Index + 1)] if Index < 499 else [],
        }
        for Index in range(500)
    }
    Graph = MagicMock(
        **{
            "items.return_value": Records.items(),
            "__iter__.side_effect": Records.__iter__,
        }
    )
    Colors = GraphColors(Graph)
    assert len(Colors) == 500
    assert Graph.items.call_count == 6
    assert Colors["0"] != Colors["499"]


# unique shapes should complete without exploring every optional unmatched subset
def TestUniqueAlign():
    First = [{"id": str(Index), "class": str(Index), "size": 8} for Index in range(200)]
    Other = [
        {"id": "right" + str(Index), "class": str(Index), "size": 8}
        for Index in range(200)
    ]
    Result = AlignGraphs(First, Other, MaxStates=1000)
    assert Result["complete"]
    assert len(Result["matches"]) == 200
    assert Result["states"] <= 401
