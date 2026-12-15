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
class AmbiguousTests(TestCase):

    # equivalent objects must stay ambiguous regardless of input ordering
    def TestAmbiguous(self) -> None:
        First = [MakeRecord("a"), MakeRecord("b")]
        Second = [MakeRecord("x"), MakeRecord("y")]
        Result = AlignGraphs(First, Second)
        self.assertEqual(Result["matches"], {})
        self.assertEqual(Result["ambiguous"], {"a": ["x", "y"], "b": ["x", "y"]})
        self.assertEqual(Result, AlignGraphs(First[::-1], Second[::-1]))

    # targets in any best tie remain possible regardless of traversal order
    def TestUnusedTies(self) -> None:
        First = [MakeRecord("a")]
        Second = [MakeRecord("x"), MakeRecord("y"), MakeRecord("z", "Other")]
        Result = AlignGraphs(First, Second)
        self.assertEqual(Result["ambiguous"], {"a": ["x", "y"]})
        self.assertEqual(Result["unmatched_right"], ["z"])
        self.assertEqual(Result, AlignGraphs(First, Second[::-1]))
