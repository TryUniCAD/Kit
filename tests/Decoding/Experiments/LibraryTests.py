# SPDX-License-Identifier: LicenseRef-PolyForm-Strict-1.0.0
# SPDX-FileCopyrightText: Copyright (c) 2026 Parashell, Odin Glynn-Martin
#
# This SPDX license identifier and copyright notice must not be
# removed, altered, or obscured. Doing so is a material breach of
# the PolyForm Strict License 1.0.0 and voids all licenses granted
# to you under it immediately and permanently.

from pytest import raises
from tools.Decoding.Experiments.SearchFormulas import SearchFormulas


# varied fixtures distinguish composition rules from coincidental numeric agreement
def BuildEvidence(Units, Outputs):
    Fields = {
        FieldName: {"width": 32, "signed": False, "endian": "big", "unit": Units}
        for FieldName, Units in Units.items()
    }
    Target = {"width": 32, "signed": False, "endian": "big", "unit": "mm"}
    Samples = [
        {"id": str(Index), "inputs": dict(zip(Fields, Values)), "output": Output}
        for Index, (Values, Output) in enumerate(
            zip([(1, 2), (2, 2), (1, 3), (3, 4)], Outputs)
        )
    ]
    return {
        "inputs": Fields,
        "target": Target,
        "training": Samples[:3],
        "holdout": Samples[3:],
    }


# sum and product require compatible units and independently varying inputs
def TestComposites():
    Request = BuildEvidence({"first": "mm", "other": "mm"}, [3, 4, 4, 7])
    assert [Entry["kind"] for Entry in SearchFormulas(Request)["accepted"]] == ["sum"]
    Request = BuildEvidence({"first": "m", "other": "m"}, [2, 4, 3, 12])
    Request["target"]["unit"] = "m*m"
    assert [Entry["kind"] for Entry in SearchFormulas(Request)["accepted"]] == [
        "product"
    ]
    Request["target"]["unit"] = "mm"
    assert SearchFormulas(Request)["accepted"] == []


# explicit unit scales must survive exact arithmetic on independent evidence
def TestUnitScale():
    Request = BuildEvidence({"first": "m"}, [1000, 2000, 1000, 3000])
    Request["training"][2]["inputs"]["first"] = 4
    Request["training"][2]["output"] = 4000
    Request["scales"] = [{"from": "m", "to": "mm", "factor": "1000"}]
    assert SearchFormulas(Request)["accepted"][0]["scale"] == "1000"


# correlated inputs provide insufficient evidence for a two input explanation
def TestCoupling():
    Request = BuildEvidence({"first": "mm", "other": "mm"}, [2, 4, 6, 8])
    for Index, Sample in enumerate(Request["training"] + Request["holdout"], 1):
        Sample["inputs"] = {"first": Index, "other": Index}
    assert SearchFormulas(Request)["accepted"] == []


# identity needs independent confirmation even when training appears trivial
def TestIdentity():
    Request = BuildEvidence({"first": "mm"}, [1, 2, 4, 3])
    Request["training"][2]["inputs"]["first"] = 4
    assert SearchFormulas(Request)["accepted"][0]["kind"] == "identity"
    Request["holdout"][0]["inputs"]["first"] = 1
    with raises(ValueError):
        SearchFormulas(Request)
