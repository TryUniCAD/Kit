# SPDX-License-Identifier: LicenseRef-PolyForm-Strict-1.0.0
# SPDX-FileCopyrightText: Copyright (c) 2026 Odin Glynn-Martin, Stephen Harcourt, James Harcourt
#
# This SPDX license identifier and copyright notice must not be
# removed, altered, or obscured. Doing so is a material breach of
# the PolyForm Strict License 1.0.0 and voids all licenses granted
# to you under it immediately and permanently.

from json import dumps as EncodeJson
from pathlib import Path as FilePath
from subprocess import run as RunProcess
from sys import executable as PythonExe

from pytest import mark as CaseMark

from tests.Research.SupervisorClient import KRepoRoot


# malformed recovery requests must fail before creating controller state or loading a verifier
@CaseMark.parametrize(
    "FieldName,FieldValue,ReasonText",
    [
        ("schema", True, "invalid capture reverification request"),
        ("producer_revision", "main", "immutable source revisions"),
        ("verifier_revision", "a" * 40, "distinct verifier revision"),
        ("producer_result_sha256", "../receipt", "immutable producer result digest"),
    ],
)
def CheckRefusal(
    TmpPath: FilePath, FieldName: str, FieldValue: object, ReasonText: str
) -> None:
    Request = {
        "schema": 1,
        "original_run": str(TmpPath),
        "producer_root": str(KRepoRoot),
        "producer_revision": "a" * 40,
        "verifier_root": str(KRepoRoot),
        "verifier_revision": "b" * 40,
        "producer_result_sha256": "c" * 64,
    }
    Request[FieldName] = FieldValue
    InputPath = TmpPath / "Request.json"
    InputPath.write_text(EncodeJson(Request), encoding="utf-8")
    OutputPath = TmpPath / "Recovery"
    Result = RunProcess(
        [
            PythonExe,
            "-B",
            str(KRepoRoot / "re/automation/InferenceGrid/Authoring/ImportCaptured.py"),
            "--request",
            str(InputPath),
            "--output",
            str(OutputPath),
        ],
        cwd=KRepoRoot,
        capture_output=True,
        text=True,
        timeout=30,
        check=False,
    )
    assert Result.returncode == 1
    assert ReasonText in Result.stderr
    assert not OutputPath.exists()
    assert InputPath.read_text(encoding="utf-8") == EncodeJson(Request)
