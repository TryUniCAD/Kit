# SPDX-License-Identifier: LicenseRef-PolyForm-Strict-1.0.0
# SPDX-FileCopyrightText: Copyright (c) 2026 Parashell, Odin Glynn-Martin
#
# This SPDX license identifier and copyright notice must not be
# removed, altered, or obscured. Doing so is a material breach of
# the PolyForm Strict License 1.0.0 and voids all licenses granted
# to you under it immediately and permanently.

from json import dumps as JsonEncode, loads as JsonDecode
from pathlib import Path as FilePath
from tempfile import TemporaryDirectory as TempDirectory
from unittest.mock import patch as PatchValue

from pytest import raises as Raises

from tools.Decoding.RunDecoding import RunDecoding


# public command execution must reuse outputs while recording actual cache hits
def TestCachedCli():
    with TempDirectory() as FolderName:
        RootPath = FilePath(FolderName)
        InputPath = RootPath / "Input.json"
        OutputPath = RootPath / "Output.json"
        ReportPath = RootPath / "Report.json"
        InputPath.write_text(
            JsonEncode(
                {
                    "operation": "align",
                    "left": [{"id": "first", "class": "pad", "size": 8}],
                    "right": [{"id": "other", "class": "pad", "size": 8}],
                }
            )
        )
        ArgValues = [
            "decode",
            "--input",
            str(InputPath),
            "--output",
            str(OutputPath),
            "--cache",
            str(RootPath / "Cache.sqlite"),
            "--decoder-version",
            "test",
            "--report",
            str(ReportPath),
        ]
        for Attempt in range(2):
            with PatchValue("sys.argv", ArgValues):
                RunDecoding()
        assert JsonDecode(OutputPath.read_text())["matches"] == {"first": "other"}
        Report = JsonDecode(ReportPath.read_text())[0]
        assert Report["calls"] == 1
        assert Report["cache_hits"] == 1
        ArgValues[ArgValues.index("test")] = "changed"
        with PatchValue("sys.argv", ArgValues):
            RunDecoding()
        assert JsonDecode(ReportPath.read_text())[0]["cache_hits"] == 0
        assert JsonDecode(ReportPath.read_text())[0]["calls"] == 1
        Request = JsonDecode(InputPath.read_text())
        Request["max_states"] = 2
        InputPath.write_text(JsonEncode(Request))
        with PatchValue("sys.argv", ArgValues):
            RunDecoding()
        Result = JsonDecode(OutputPath.read_text())
        assert Result["states"] == 2
        assert Result["complete"] is False
        for FieldName in ("matches", "ambiguous", "unmatched_left", "unmatched_right"):
            assert not Result[FieldName]


# accidental path aliases must fail before destroying source evidence
def TestCliAliases():
    with TempDirectory() as FolderName:
        InputPath = FilePath(FolderName) / "Input.json"
        InputPath.write_text("{}")
        with PatchValue(
            "sys.argv",
            [
                "decode",
                "--input",
                str(InputPath),
                "--output",
                str(InputPath),
                "--cache",
                str(InputPath),
                "--decoder-version",
                "test",
            ],
        ):
            with Raises(SystemExit) as Failure:
                RunDecoding()
        assert Failure.value.code == 2
        assert InputPath.read_text() == "{}"
