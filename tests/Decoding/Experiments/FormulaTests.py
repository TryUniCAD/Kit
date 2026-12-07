# SPDX-License-Identifier: LicenseRef-PolyForm-Strict-1.0.0
# SPDX-FileCopyrightText: Copyright (c) 2026 Parashell, Odin Glynn-Martin
#
# This SPDX license identifier and copyright notice must not be
# removed, altered, or obscured. Doing so is a material breach of
# the PolyForm Strict License 1.0.0 and voids all licenses granted
# to you under it immediately and permanently.

from pytest import raises
from tools.Decoding.Experiments.SearchFormulas import SearchFormulas
from tools.Decoding.Experiments.FieldTypes import FieldType


# explicit fixtures expose exact arithmetic and holdout behavior without an oracle
def MakeEvidence():
    Field = {"width": 16, "signed": True, "endian": "little", "unit": "mm"}
    return {
        "inputs": {"length": Field},
        "target": Field,
        "training": [
            {"id": str(Value), "inputs": {"length": Value}, "output": 2 * Value + 1}
            for Value in (1, 2, 3)
        ],
        "holdout": [{"id": "held", "inputs": {"length": 4}, "output": 9}],
        "scales": [{"from": "mm", "to": "mm", "factor": "2"}],
        "offsets": ["1"],
    }


# exact candidates must fail when independent evidence contradicts training
def TestAffine():
    Request = MakeEvidence()
    assert SearchFormulas(Request)["accepted"][0]["scale"] == "2"
    Request["holdout"][0]["output"] = 10
    assert SearchFormulas(Request)["accepted"] == []
    Request["holdout"][0]["id"] = "1"
    with raises(ValueError):
        SearchFormulas(Request)


# representation constraints must reject overflow and decode declared endian bytes
def TestFieldTypes():
    Field = FieldType({"width": 8, "signed": True, "endian": "big", "unit": "count"})
    assert Field.DecodeValue({"hex": "ff"}) == -1
    with raises(ValueError):
        Field.DecodeValue(128)
    with raises(ValueError):
        Field.DecodeValue("1/2")


# search budgets must bound grammar evaluation and expose incomplete enumeration
def TestBudget():
    Request = MakeEvidence()
    Request["budget"] = 1
    Result = SearchFormulas(Request)
    assert Result["tested"] == 1
    assert Result["budget_exhausted"]
