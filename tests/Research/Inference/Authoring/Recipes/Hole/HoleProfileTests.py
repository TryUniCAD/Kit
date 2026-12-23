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


# retained native records cross the actual verifier process boundary without admitting missing scope evidence
def CheckProfiles(TmpPath: FilePath) -> None:
    Evidence = KRepoRoot / "re/automation/Acceptance/CatalogueSimpleHole"
    Receipt = TmpPath / "ProfileReplay.json"
    Process = RunProcess(
        [
            str(PythonExe),
            "-B",
            str(Evidence / "ReplayProfiles.py"),
            "--input",
            str(Evidence / "ProfileInputs.json"),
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
    assert Report["hole_profiles_verified"] == 48
    assert Report["extrusion_two_region_controls"] == 1
    assert len(Report["tamper_controls"]) == 9
    assert all(Entry["refused"] for Entry in Report["tamper_controls"])
    assert len(Report["whole_native_rejections"]) == 48
    assert Report["old_whole_native_admitted"] == 0
    assert Report["original_native_verified"] == 0
    assert Report["native_oracle_used"] is False
    assert Report["original_native_verdicts_changed"] is False
    assert Report["findings"] == []
