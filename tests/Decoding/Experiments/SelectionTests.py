# SPDX-License-Identifier: LicenseRef-PolyForm-Strict-1.0.0
# SPDX-FileCopyrightText: Copyright (c) 2026 Parashell, Odin Glynn-Martin
#
# This SPDX license identifier and copyright notice must not be
# removed, altered, or obscured. Doing so is a material breach of
# the PolyForm Strict License 1.0.0 and voids all licenses granted
# to you under it immediately and permanently.

from tools.Decoding.Experiments.SelectSamples import SelectSamples


# selection must honor evidence separation and deterministic resource limits
def TestSelection():
    Request = {
        "hypotheses": [
            {"id": "first", "predictions": {"alpha": 1, "bravo": 1, "held": 0}},
            {"id": "other", "predictions": {"alpha": 2, "bravo": 2, "held": 1}},
        ],
        "candidates": [{"id": "bravo"}, {"id": "alpha"}, {"id": "held"}],
        "holdout_ids": ["held"],
        "budget": "1",
        "limit": 2,
    }
    Result = SelectSamples(Request)
    assert [Entry["id"] for Entry in Result["selected"]] == ["alpha"]
    Request["observations"] = {"alpha": 1}
    assert SelectSamples(Request)["survivors"] == ["first"]
    assert SelectSamples(Request)["selected"] == []


# contradictory observations and invalid evidence must never consume the holdout
def TestSelectError():
    from pytest import raises

    Request = {
        "hypotheses": [],
        "candidates": [],
        "holdout_ids": ["held"],
        "observations": {"held": 1},
    }
    with raises(ValueError):
        SelectSamples(Request)
    Request = {"hypotheses": [], "candidates": [{"id": "first", "cost": "0"}]}
    with raises(ValueError):
        SelectSamples(Request)
