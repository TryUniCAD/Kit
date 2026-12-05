# SPDX-License-Identifier: LicenseRef-PolyForm-Strict-1.0.0
# SPDX-FileCopyrightText: Copyright (c) 2026 Odin Glynn-Martin, Stephen Harcourt, James Harcourt
#
# This SPDX license identifier and copyright notice must not be
# removed, altered, or obscured. Doing so is a material breach of
# the PolyForm Strict License 1.0.0 and voids all licenses granted
# to you under it immediately and permanently.

from json import loads as DecodeJson
from pathlib import Path as FilePath
from subprocess import run as RunProcess
from sys import executable as PythonExe

from tests.Research.SupervisorClient import KRepoRoot

# authentic measured scale records and deliberate identity faults cross the complete native verifier in a fresh process


def CheckMeasured(TmpPath: FilePath) -> None:
    Evidence = KRepoRoot / "re/automation/Acceptance/CatalogueScaleBody/Scope"
    Receipt = TmpPath / "VerifiedReplay.json"
    Process = RunProcess(
        [
            str(PythonExe),
            "-B",
            str(Evidence / "ReplayVerified.py"),
            "--input",
            str(Evidence / "NativeInputs.json"),
            "--output",
            str(Receipt),
        ],
        cwd=KRepoRoot,
        capture_output=True,
        text=True,
        check=False,
        timeout=60,
    )
    assert Process.returncode == 0, Process.stdout + Process.stderr
    Report = DecodeJson(Receipt.read_bytes())
    assert len(Report["authentic_verified_readings"]) == 8
    assert len(Report["tamper_refusals"]) == 14
    assert Report["native_oracle_used"] is False
    assert Report["original_artifacts_changed"] is False
    assert Report["new_delivery_native_qualification_claimed"] is False
