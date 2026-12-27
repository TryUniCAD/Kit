# SPDX-License-Identifier: LicenseRef-PolyForm-Strict-1.0.0
# SPDX-FileCopyrightText: Copyright (c) 2026 Parashell, Odin Glynn-Martin
#
# This SPDX license identifier and copyright notice must not be
# removed, altered, or obscured. Doing so is a material breach of
# the PolyForm Strict License 1.0.0 and voids all licenses granted
# to you under it immediately and permanently.

from unittest import TestCase
from tools.Decoding.Structure.AlignGraphs import AlignGraphs


from tests.Decoding.Structure.StructureCases import MakeRecord


# focused cases isolate one research contract for independent verification
class AlignLimits(TestCase):

    # partial exploration must not publish unproven correspondences
    def TestAlignBudget(self) -> None:
        Result = AlignGraphs([MakeRecord("a")], [MakeRecord("b")], 1)
        self.assertFalse(Result["complete"])
        self.assertEqual(Result["matches"], {})

    # budget exhaustion must never publish provisional correspondences
    def TestExactBudget(self) -> None:
        First = [MakeRecord("a"), MakeRecord("b")]
        Second = [MakeRecord("x"), MakeRecord("y"), MakeRecord("z")]
        Result = AlignGraphs(First, Second)
        StateCount = Result["states"]
        self.assertTrue(Result["complete"])
        self.assertEqual(AlignGraphs(First, Second, StateCount), Result)
        Result = AlignGraphs(First, Second, StateCount - 1)
        self.assertFalse(Result["complete"])
        self.assertFalse(Result["matches"])
        self.assertFalse(Result["ambiguous"])
        self.assertFalse(Result["unmatched_left"])
        self.assertFalse(Result["unmatched_right"])
