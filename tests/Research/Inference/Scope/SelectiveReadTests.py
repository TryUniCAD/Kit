# SPDX-License-Identifier: LicenseRef-PolyForm-Strict-1.0.0
# SPDX-FileCopyrightText: Copyright (c) 2026 Parashell, Odin Glynn-Martin
#
# This SPDX license identifier and copyright notice must not be
# removed, altered, or obscured. Doing so is a material breach of
# the PolyForm Strict License 1.0.0 and voids all licenses granted
# to you under it immediately and permanently.

from hashlib import sha256
from importlib import import_module
from json import loads
from pathlib import Path
from pytest import MonkeyPatch as PatchType
from sys import path as ModulePaths
from shutil import copyfile
from sqlite3 import connect
from subprocess import check_output

# the public working runner must consume the exact checkout tested here
KRootPath = Path(__file__).resolve().parents[4]


# new rules must wake matching records even when no earlier interpretation succeeded
def CheckRecords(MonkeyPatch: PatchType) -> None:
    MonkeyPatch.setattr(
        "sys.path",
        [
            str(KRootPath / "re/automation/InferenceGrid/Authoring/Independent"),
            str(KRootPath / "re/automation"),
            *ModulePaths,
        ],
    )
    Survey = import_module("SourceConditions").survey
    Select = import_module("Dependencies.RuleIndex").SelectRules
    Samples = [
        KRootPath
        / "re/automation/PairedCaptures/P05/solidworks-c3d4361662e0/P05-solidworks-baseline-a.SLDPRT",
        KRootPath
        / "re/solidworks/examples/Single Turbo Dual Overhead Cam V8 - KDP - 2024/COJINETE INFERIOR.SLDPRT",
    ]
    Parts = Survey(
        str(KRootPath),
        [[str(Sample), sha256(Sample.read_bytes()).hexdigest()] for Sample in Samples],
    )
    Entry = dict(
        knowledge_sha256="a" * 64, history_sha256="b" * 64, binding_sha256="c" * 64
    )
    Scope = dict(
        container_version=4,
        generation=[14000, 19000],
        native_class="moRevolution_c",
        schema=64,
    )
    Rules = [(Entry, Scope)]
    assert Select(Parts[0], Rules, "new")["rules"] == [Entry]
    assert Select(Parts[1], Rules, "new") == Select(Parts[1], [], "old")
    assert Select(Parts[0], Rules, "new") != Select(Parts[0], [], "old")
    assert Select(dict(reason="missing"), Rules, "new")["roster_sha256"] == "new"
    assert (
        Select(Parts[0], [(Entry, dict(Scope, restrictions="unknown"))], "new")[
            "roster_sha256"
        ]
        == "new"
    )


# a rejected candidate must refresh custody without rewriting verified strict evidence
def CheckResume(TmpPath: Path, MonkeyPatch: PatchType) -> None:
    MonkeyPatch.setattr(
        "sys.path",
        [
            str(KRootPath / "re/automation/InferenceGrid/Authoring/Independent"),
            str(KRootPath / "re/automation"),
            *ModulePaths,
        ],
    )
    Intake = import_module("GapIntake")
    Atomic = import_module("GapProgress").atomic
    Knowledge = TmpPath / "Knowledge"
    import_module("GapKnowledge").Store(Knowledge).db.close()
    Folder = TmpPath / "Parts"
    Folder.mkdir()
    _ = copyfile(import_module("CheckGapIntake").SOURCE, Folder / "part.SLDPRT")
    State = TmpPath / "Intake"
    Revision = check_output(
        ["git", "rev-parse", "HEAD"], cwd=KRootPath, text=True
    ).strip()
    Config = dict(
        folder=str(Folder),
        state=str(State),
        revision=Revision,
        reader=dict(
            root=str(KRootPath), revision=Revision, reviewed_rules=str(Knowledge)
        ),
    )
    with Intake.owner(State):
        Intake.refresh(Config, Atomic)
    (Output,) = State.glob("Reads-*/Runs/*/Output/Documents.json")
    (Checkpoint,) = Output.parent.glob("*/StrictRead.json")
    Original = Checkpoint.read_bytes()
    First = loads(Output.read_bytes())["reviewed_roster"]["sha256"]
    HoldCandidate(Knowledge)
    with Intake.owner(State):
        Intake.refresh(Config, Atomic)
    Report = loads(Output.read_bytes())
    (Entry,) = Report["documents"].values()
    assert Entry["read_reused"] and Entry["strict"]
    assert Checkpoint.read_bytes() == Original
    assert Entry["reviewed_read"]["execution_roster_sha256"] == First
    assert (
        Entry["reviewed_read"]["roster_sha256"]
        == Report["reviewed_roster"]["sha256"]
        != First
    )

    VerifyIndex(State)


# diagnostics must follow native owners instead of every record in a part
def VerifyIndex(State: Path) -> None:
    Batches = list((State / "Batches").glob("*/Ranking.json"))
    assert len(Batches) == 2
    for Batch in Batches:
        Index = loads(Batch.read_bytes())["dependency_index"]
        assert any(
            Record["native_class"] == "moExtrusion_c" and Record["schema"] == 64
            for Record in Index["unresolved"]
        )
        assert all(
            Record["category"] == "housekeeping"
            for Record in Index["unresolved"]
            if Record["native_class"] == "moCommentsFolder_c"
        )


# the roster should change even when no new rule can execute
def HoldCandidate(Knowledge: Path) -> None:
    with connect(Knowledge / "Knowledge.sqlite3") as Database:
        Value = b"{}"
        Digest = sha256(Value).hexdigest()
        _ = Database.execute("INSERT INTO objects VALUES (?,?)", (Digest, Value))
        _ = Database.execute(
            "INSERT INTO candidates VALUES (?,?,?)", (Digest, "held-rule", "synthetic")
        )


# only affected evidence should invalidate completed nonrepair work
def CheckJobScope(MonkeyPatch: PatchType) -> None:
    MonkeyPatch.setattr(
        "sys.path",
        [
            str(KRootPath / "re/automation/InferenceGrid/Authoring/Independent"),
            str(KRootPath / "re/automation"),
            *ModulePaths,
        ],
    )
    Scope = import_module("Dependencies.JobScope").JobScope
    Source = "a" * 64
    Rules: list[str] = []
    Parts = {
        Source: dict(
            strict=True, reviewed_fields={}, rule_dependencies=dict(rules=Rules)
        )
    }
    Before = dict(parts=Parts, reviewed_roster_sha256="b" * 64)
    After = dict(parts=Parts, reviewed_roster_sha256="c" * 64)
    Initial = Scope(Before, [Source], "retained_controls")
    assert Initial == Scope(After, [Source], "retained_controls")
    assert Scope(Before, [Source], "repair_tool") != Scope(
        After, [Source], "repair_tool"
    )
    assert Scope(Before, ["unknown"], "retained_controls") != Scope(
        After, ["unknown"], "retained_controls"
    )
    Rules.append("new")
    assert Initial != Scope(After, [Source], "retained_controls")
