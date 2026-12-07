# SPDX-License-Identifier: LicenseRef-PolyForm-Strict-1.0.0
# SPDX-FileCopyrightText: Copyright (c) 2026 Parashell, Odin Glynn-Martin
#
# This SPDX license identifier and copyright notice must not be
# removed, altered, or obscured. Doing so is a material breach of
# the PolyForm Strict License 1.0.0 and voids all licenses granted
# to you under it immediately and permanently.

from sys import executable
from unittest import TestCase
from pytest import raises as Raises
from tools.Decoding.Structure.CommandOracle import CommandOracle


# focused cases isolate one research contract for independent verification
class OracleTests(TestCase):

    # executable status codes must separate failures from infrastructure problems
    def TestOracle(Self):
        Command = [
            executable,
            "-c",
            'import json,sys; print(json.dumps({"signature":"observed"})); sys.exit(1)',
        ]
        Self.assertEqual(
            CommandOracle(Command)([]), {"failed": True, "signature": "observed"}
        )
        Self.assertEqual(
            CommandOracle([executable, "-c", "pass"])([]), {"failed": False}
        )
        for Script in (
            "raise SystemExit(2)",
            "raise SystemExit(1)",
            "import time; time.sleep(1)",
        ):
            with Self.assertRaises(ValueError):
                CommandOracle([executable, "-c", Script], Timeout=0.1)([])


# invalid commands and unbounded timeouts must fail before launching any process
def TestOracleArgs():
    for Command in ("python", [], [""], [None]):
        with Raises(ValueError):
            CommandOracle(Command)
    for Timeout in (0, -1, float("nan"), float("inf")):
        with Raises(ValueError):
            CommandOracle([executable], Timeout)
