# SPDX-License-Identifier: LicenseRef-PolyForm-Strict-1.0.0
# SPDX-FileCopyrightText: Copyright (c) 2026 Odin Glynn-Martin, Stephen Harcourt, James Harcourt
#
# This SPDX license identifier and copyright notice must not be
# removed, altered, or obscured. Doing so is a material breach of
# the PolyForm Strict License 1.0.0 and voids all licenses granted
# to you under it immediately and permanently.

from hashlib import sha256 as DigestBytes
from json import dumps as EncodeJson, loads as DecodeJson
from pathlib import Path as FilePath
from subprocess import run as RunProcess
from sys import executable as PythonExe


# a sealed process result protects the independent datum geometry and public refusal evidence
def CheckDatumState() -> None:
    RepoPath = FilePath(__file__).resolve().parents[4]
    Result = RunProcess(
        [PythonExe, "-B", "re/automation/FusionDatumPrism/VerifyDatumPrism.py"],
        cwd=RepoPath,
        capture_output=True,
        timeout=120,
        check=False,
    )
    assert Result.returncode == 0, Result.stderr.decode(errors="replace")
    Report = DecodeJson(Result.stdout)
    assert Report["state"]["json_bytes"] == 3218796
    assert Report["state"]["sha256"] == (
        "63e0951def5756efdc49ba0c569115efc040645d72052ac16b7cf35be5dad5e2"
    )
    Report["state"]["json_bytes"] = 3201354
    Report["state"][
        "sha256"
    ] = "c10329e35264b5862fd031b8023d5189d6ba815b23b25d2e398ca78462c4ecbe"
    ReportBytes = (
        EncodeJson(Report, indent=2, sort_keys=True, allow_nan=False) + "\n"
    ).encode()
    ActualDigest = DigestBytes(ReportBytes).hexdigest()
    assert (
        ActualDigest
        == "8fb0b77a5d097c95119649ab550a3718b93f567d9652b8f6b40cc956cd1f65e2"
    )
