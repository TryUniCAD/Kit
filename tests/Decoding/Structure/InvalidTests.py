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
class InvalidTests(TestCase):

    # dangling references and duplicate identifiers invalidate research evidence
    def TestInvalid(Self):
        for Records in (
            [MakeRecord("a", Owner="missing")],
            [MakeRecord("a"), MakeRecord("a")],
            [MakeRecord("a", Refers=["missing"])],
        ):
            with Self.assertRaises(ValueError):
                AlignGraphs(Records, [])
