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
class CyclicTests(TestCase):

    # reordered cyclic references should retain identity when distinguished by neighbors
    def TestCyclic(Self):
        First = [MakeRecord("a", "Root", Refers=["b"]), MakeRecord("b", Refers=["a"])]
        Second = [
            MakeRecord("y", Refers=["x"]),
            MakeRecord("z", "Extra"),
            MakeRecord("x", "Root", Refers=["y"]),
        ]
        Result = AlignGraphs(First, Second)
        Self.assertEqual(Result["matches"], {"a": "x", "b": "y"})
        Self.assertEqual(Result["unmatched_right"], ["z"])
