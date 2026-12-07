# SPDX-License-Identifier: LicenseRef-PolyForm-Strict-1.0.0
# SPDX-FileCopyrightText: Copyright (c) 2026 Parashell, Odin Glynn-Martin
#
# This SPDX license identifier and copyright notice must not be
# removed, altered, or obscured. Doing so is a material breach of
# the PolyForm Strict License 1.0.0 and voids all licenses granted
# to you under it immediately and permanently.

from pytest import raises
from tools.Decoding.Experiments.RankFeatures import RankFeatures


# shared dependencies deserve credit once per affected corpus document
def TestPriorities():
    Request = {
        "features": [
            {"id": "sketch", "dependencies": [], "cost": "2"},
            {"id": "revolve", "dependencies": ["sketch"], "cost": "1"},
            {"id": "direct", "dependencies": [], "cost": "1"},
        ],
        "documents": [
            {"id": "part", "requires": ["sketch", "revolve"], "weight": "6"},
            {"id": "other", "requires": ["direct"], "weight": "2"},
        ],
    }
    Result = RankFeatures(Request)["ranked"]
    assert [Entry["id"] for Entry in Result] == ["sketch", "direct"]
    assert Result[0]["score"] == "3"
    Request["features"][0]["dependencies"] = ["revolve"]
    with raises(ValueError):
        RankFeatures(Request)


# invalid estimates must fail instead of producing misleading rankings
def TestInvalidCost():
    with raises(ValueError):
        RankFeatures(
            {
                "features": [{"id": "broken", "cost": "0", "dependencies": []}],
                "documents": [],
            }
        )
