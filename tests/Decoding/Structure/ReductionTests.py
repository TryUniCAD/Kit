# SPDX-License-Identifier: LicenseRef-PolyForm-Strict-1.0.0
# SPDX-FileCopyrightText: Copyright (c) 2026 Parashell, Odin Glynn-Martin
#
# This SPDX license identifier and copyright notice must not be
# removed, altered, or obscured. Doing so is a material breach of
# the PolyForm Strict License 1.0.0 and voids all licenses granted
# to you under it immediately and permanently.

from copy import deepcopy
from unittest import TestCase
from tools.Decoding.Structure.ReduceHistory import ReduceHistory


from StructureCases import MakeRecord, CheckFailure


# focused cases isolate one research contract for independent verification
class ReductionTests(TestCase):

    # reduction must retain dependencies and simplify only while preserving observed failure
    def TestReduction(Self):
        History = [
            MakeRecord("owner"),
            MakeRecord("failure", Owner="owner"),
            MakeRecord("noise"),
        ]
        History[1]["params"] = {"value": 10}
        Original = deepcopy(History)
        Result = ReduceHistory(
            History,
            CheckFailure,
            "threshold",
            [{"feature": "failure", "parameter": "value", "values": [0, 1, 2]}],
        )
        Self.assertEqual(
            [Record["id"] for Record in Result["history"]], ["owner", "failure"]
        )
        Self.assertEqual(Result["history"][1]["params"]["value"], 2)
        Self.assertFalse(Result["budget_exhausted"])
        Self.assertEqual(History, Original)
