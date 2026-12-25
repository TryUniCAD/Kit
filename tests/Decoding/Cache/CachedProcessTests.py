# SPDX-License-Identifier: LicenseRef-PolyForm-Strict-1.0.0
# SPDX-FileCopyrightText: Copyright (c) 2026 Parashell, Odin Glynn-Martin
#
# This SPDX license identifier and copyright notice must not be
# removed, altered, or obscured. Doing so is a material breach of
# the PolyForm Strict License 1.0.0 and voids all licenses granted
# to you under it immediately and permanently.

from json import dumps as JsonEncode, loads as JsonDecode
from pathlib import Path as FilePath
from subprocess import run as RunProcess
from sys import executable as PythonPath
from tempfile import TemporaryDirectory as TempDirectory


# independent processes verify durable reuse and decoder version invalidation at the public command boundary
def TestCacheCli() -> None:
    with TempDirectory() as FolderName:
        RootPath = FilePath(FolderName)
        InputPath = RootPath / "Input.json"
        OutputPath = RootPath / "Output.json"
        ReportPath = RootPath / "Report.json"
        _ = InputPath.write_text(
            JsonEncode(
                {
                    "operation": "align",
                    "left": [{"id": "first", "class": "pad", "size": 8}],
                    "right": [{"id": "other", "class": "pad", "size": 8}],
                }
            )
        )
        Command = [
            PythonPath,
            "-m",
            "tools.Decoding.RunDecoding",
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
        for _ in range(2):
            Result = RunProcess(Command, capture_output=True, text=True, timeout=30)
            assert Result.returncode == 0, Result.stderr
        assert JsonDecode(OutputPath.read_text())["matches"] == {"first": "other"}
        Report = JsonDecode(ReportPath.read_text())[0]
        assert Report["calls"] == 1
        assert Report["cache_hits"] == 1
        AssertCacheMut(Command, InputPath, OutputPath, ReportPath)


# version and input changes invalidate cached evidence at the public process boundary
def AssertCacheMut(
    Command: list[str], InputPath: FilePath, OutputPath: FilePath, ReportPath: FilePath
) -> None:
    Command[Command.index("test")] = "changed"
    Result = RunProcess(Command, capture_output=True, text=True, timeout=30)
    assert Result.returncode == 0, Result.stderr
    Report = JsonDecode(ReportPath.read_text())[0]
    assert Report["calls"] == 1
    assert Report["cache_hits"] == 0
    Request = JsonDecode(InputPath.read_text())
    Request["max_states"] = 2
    _ = InputPath.write_text(JsonEncode(Request))
    Process = RunProcess(Command, capture_output=True, text=True, timeout=30)
    assert Process.returncode == 0, Process.stderr
    Result = JsonDecode(OutputPath.read_text())
    assert Result["states"] == 2
    assert Result["complete"] is False
    for FieldName in ("matches", "ambiguous", "unmatched_left", "unmatched_right"):
        assert not Result[FieldName]
