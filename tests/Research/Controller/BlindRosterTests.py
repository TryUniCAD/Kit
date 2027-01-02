# SPDX-License-Identifier: LicenseRef-PolyForm-Strict-1.0.0
# SPDX-FileCopyrightText: Copyright (c) 2026 Parashell, Odin Glynn-Martin
#
# This SPDX license identifier and copyright notice must not be
# removed, altered, or obscured. Doing so is a material breach of
# the PolyForm Strict License 1.0.0 and voids all licenses granted
# to you under it immediately and permanently.

from argparse import Namespace
from importlib import import_module as ImportModule
from json import dumps as EncodeJson
from pathlib import Path as FilePath
from sys import modules as Modules, path as SearchPath
from unittest.mock import patch as Patch


# a successful chain alone cannot establish that the reviewed roster contains the candidate
def CheckRoster(TmpPath: FilePath) -> None:
    Scripts = (
        FilePath(__file__).resolve().parents[3]
        / "re/automation/InferenceGrid/Authoring/Independent"
    )
    Identity = "a" * 64
    Reader = dict(
        rule_id="sample",
        family="sample",
        reader_root=str(TmpPath),
        reader_revision="b" * 40,
    )
    Options = Namespace(
        record=TmpPath, evaluations=TmpPath, record_sha256=Identity, store=TmpPath
    )
    Report: dict[str, object] = {}
    with Patch.dict(Modules), Patch("sys.path", [str(Scripts), *SearchPath]):
        Command = ImportModule("SubmitBlindRule")
        Knowledge = ImportModule("GapKnowledge")
        Knowledge.Store(TmpPath / "Knowledge").db.close()
        with (
            Patch.object(Command, "blind_record", return_value=Reader),
            Patch.object(Command.subprocess, "run", return_value=ChainResult(Identity)),
        ):
            assert Command.submit(Options, Report) == 3
    assert Report["stage"] == "roster"
    assert Report["reasons"] == [
        "exact candidate is absent from the reviewed rule roster"
    ]
    assert Report["reviewed_roster_sha256"]


# fixed validation evidence isolates the handoff to the actual knowledge database
def ChainResult(Identity: str) -> Namespace:
    Decision = dict(
        schema_version=1,
        rule_id="sample",
        knowledge_sha256=Identity,
        verdict="validated",
        reasons=[],
        evaluations=[dict(path="sample", sha256="c" * 64, role="validation")],
        write_rule=False,
        evidence_level="blind",
    )
    Payload = dict(
        input_knowledge_sha256=Identity,
        knowledge_sha256=Identity,
        verdict=Decision,
        lookup=dict(status="validated", knowledge_sha256=Identity),
    )
    return Namespace(returncode=0, stdout=EncodeJson(Payload), stderr="")
