# SPDX-License-Identifier: LicenseRef-PolyForm-Strict-1.0.0
# SPDX-FileCopyrightText: Copyright (c) 2026 Parashell, Odin Glynn-Martin
#
# This SPDX license identifier and copyright notice must not be
# removed, altered, or obscured. Doing so is a material breach of
# the PolyForm Strict License 1.0.0 and voids all licenses granted
# to you under it immediately and permanently.

from unittest import TestCase
from tools.Decoding.Structure.ReduceHistory import ReduceHistory


from StructureCases import MakeRecord, CheckFailure


# focused cases isolate one research contract for independent verification
class CycleReduce(TestCase):

    # cyclic dependencies must be removed together without orphaned references
    def TestReduceCycle(Self):
        History = [
            MakeRecord("cyclea", Refers=["cycleb"]),
            MakeRecord("cycleb", Refers=["cyclea"]),
            MakeRecord("failure"),
        ]
        History[2]["params"] = {"value": 2}
        Result = ReduceHistory(History, CheckFailure, "threshold")
        Self.assertEqual([Record["id"] for Record in Result["history"]], ["failure"])
