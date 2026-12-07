# SPDX-License-Identifier: LicenseRef-PolyForm-Strict-1.0.0
# SPDX-FileCopyrightText: Copyright (c) 2026 Parashell, Odin Glynn-Martin
#
# This SPDX license identifier and copyright notice must not be
# removed, altered, or obscured. Doing so is a material breach of
# the PolyForm Strict License 1.0.0 and voids all licenses granted
# to you under it immediately and permanently.

from unittest import TestCase
from tools.Decoding.Structure.ReduceHistory import ReduceHistory


from StructureCases import CheckFailure


# focused cases isolate one research contract for independent verification
class ReduceLimits(TestCase):

    # budgets and signatures constrain claims even when the baseline reproduces
    def TestReduceBudget(Self):
        History = [{"id": "failure", "params": {"value": 2}}]
        Result = ReduceHistory(History, CheckFailure, "threshold", MaxEvals=1)
        Self.assertEqual(Result["evaluations"], 1)
        Self.assertEqual(Result["minimality"], "unknown")
        with Self.assertRaises(ValueError):
            ReduceHistory(History, CheckFailure, "other")
