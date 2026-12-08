# SPDX-License-Identifier: LicenseRef-PolyForm-Strict-1.0.0
# SPDX-FileCopyrightText: Copyright (c) 2026 Parashell, Odin Glynn-Martin
#
# This SPDX license identifier and copyright notice must not be
# removed, altered, or obscured. Doing so is a material breach of
# the PolyForm Strict License 1.0.0 and voids all licenses granted
# to you under it immediately and permanently.

from json import dumps, loads
from pathlib import Path
from subprocess import run
from sys import executable
from tempfile import TemporaryDirectory
from unittest import TestCase


from tests.Decoding.Structure.StructureCases import MakeRecord


# focused cases isolate one research contract for independent verification
class CliRoutesTests(TestCase):

    # both cli routes must consume archived json and emit machine readable results
    def TestCliRoutes(Self):
        with TemporaryDirectory() as Folder:
            InputPath = Path(Folder) / "input.json"
            OutputPath = Path(Folder) / "output.json"
            InputPath.write_text(dumps([MakeRecord("entry")]))
            BaseArgs = [executable, "-m", "tools.Decoding.Structure.RunStructure"]
            Result = run(
                BaseArgs
                + [
                    "align",
                    "--left",
                    str(InputPath),
                    "--right",
                    str(InputPath),
                    "--output",
                    str(OutputPath),
                ],
                capture_output=True,
                text=True,
            )
            Self.assertEqual(Result.returncode, 0, Result.stderr)
            Self.assertEqual(
                loads(OutputPath.read_text())["matches"], {"entry": "entry"}
            )
            InputPath.write_text(dumps({"history": [{"id": "failure"}]}))
            Script = 'import sys,json; value=json.load(sys.stdin); print(json.dumps({"signature":"nonempty"})); sys.exit(1 if value["history"] else 0)'
            Result = run(
                BaseArgs
                + [
                    "reduce",
                    "--input",
                    str(InputPath),
                    "--output",
                    str(OutputPath),
                    "--signature",
                    "nonempty",
                    "--predicate",
                    executable,
                    "-c",
                    Script,
                ],
                capture_output=True,
                text=True,
            )
            Self.assertEqual(Result.returncode, 0, Result.stderr)
            Self.assertEqual(
                loads(OutputPath.read_text())["history"], [{"id": "failure"}]
            )
