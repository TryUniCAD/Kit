# SPDX-License-Identifier: LicenseRef-PolyForm-Strict-1.0.0
# SPDX-FileCopyrightText: Copyright (c) 2026 Parashell, Odin Glynn-Martin
#
# This SPDX license identifier and copyright notice must not be
# removed, altered, or obscured. Doing so is a material breach of
# the PolyForm Strict License 1.0.0 and voids all licenses granted
# to you under it immediately and permanently.

from unittest import TestCase
from tools.Decoding.Structure.AlignGraphs import AlignGraphs


from StructureCases import MakeRecord


# focused cases isolate one research contract for independent verification
class AlignLimits(TestCase):

    # partial exploration must not publish unproven correspondences
    def TestAlignBudget(Self):
        Result = AlignGraphs([MakeRecord("a")], [MakeRecord("b")], 1)
        Self.assertFalse(Result["complete"])
        Self.assertEqual(Result["matches"], {})

    # budget exhaustion must never publish provisional correspondences
    def TestExactBudget(Self):
        First = [MakeRecord("a"), MakeRecord("b")]
        Second = [MakeRecord("x"), MakeRecord("y"), MakeRecord("z")]
        Result = AlignGraphs(First, Second)
        StateCount = Result["states"]
        Self.assertTrue(Result["complete"])
        Self.assertEqual(AlignGraphs(First, Second, StateCount), Result)
        Result = AlignGraphs(First, Second, StateCount - 1)
        Self.assertFalse(Result["complete"])
        for FieldName in ("matches", "ambiguous", "unmatched_left", "unmatched_right"):
            Self.assertFalse(Result[FieldName])
