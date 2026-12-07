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
class OwnerRefsTests(TestCase):

    # owners distinguish storage twins whose traversal order has changed
    def TestOwnerRefs(Self):
        First = [
            MakeRecord("root", "Root"),
            MakeRecord("child", Owner="root"),
            MakeRecord("other"),
        ]
        Second = [
            MakeRecord("free"),
            MakeRecord("owned", Owner="parent"),
            MakeRecord("parent", "Root"),
        ]
        Self.assertEqual(
            AlignGraphs(First, Second)["matches"],
            {"root": "parent", "child": "owned", "other": "free"},
        )
