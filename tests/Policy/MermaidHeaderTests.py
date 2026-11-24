# SPDX-License-Identifier: LicenseRef-PolyForm-Strict-1.0.0
# SPDX-FileCopyrightText: Copyright (c) 2026 Parashell, Odin Glynn-Martin
#
# This SPDX license identifier and copyright notice must not be
# removed, altered, or obscured. Doing so is a material breach of
# the PolyForm Strict License 1.0.0 and voids all licenses granted
# to you under it immediately and permanently.

from pathlib import Path as FilePath
from tempfile import TemporaryDirectory as TempDirectory
from unittest import TestCase as UnitCase

from tests.Policy.SpdxHeadersTest import LoadGuard


# mermaid documents need their native comment syntax without weakening exact notice checks
class TestMmdHeader(UnitCase):

    # valid diagrams must pass while missing truncated and foreign style notices remain rejected
    def TestMmdNotice(self) -> None:
        GuardModule = LoadGuard()
        CanonLines = GuardModule.LoadCanon()
        HeaderLines = GuardModule.RenderLines(CanonLines, "%%")
        self.assertIn("", HeaderLines)
        self.assertNotIn("%%", HeaderLines)
        Cases = (
            (HeaderLines, True),
            ([], False),
            (HeaderLines[:-1], False),
            (GuardModule.RenderLines(CanonLines, "#"), False),
            ([HeaderLines[0].replace("Strict", "Other"), *HeaderLines[1:]], False),
        )
        with TempDirectory() as TempName:
            RootPath = FilePath(TempName)
            SourcePath = RootPath / "Diagram.mmd"
            for NoticeLines, Expected in Cases:
                SourcePath.write_text(
                    "\n".join([*NoticeLines, "flowchart TB", "Alpha --> Bravo", ""]),
                    encoding="utf-8",
                )
                IsValid, ReasonText = GuardModule.CheckFile(
                    SourcePath, CanonLines, RootPath
                )
                self.assertEqual(IsValid, Expected, ReasonText)
