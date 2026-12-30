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
from shutil import copyfile
from sqlite3 import connect
from subprocess import check_output
from sys import path

# the public working runner must consume the exact checkout tested here
RootPath = Path(__file__).resolve().parents[4]
path.insert(0, str(RootPath / "re/automation/InferenceGrid/Authoring/Independent"))


# new rules must wake matching records even when no earlier interpretation succeeded
def CheckRecords() -> None:
    Survey = import_module("SourceConditions").survey
    Select = import_module("Dependencies.RuleIndex").SelectRules
    Samples = [
        RootPath
        / "re/automation/PairedCaptures/P05/solidworks-c3d4361662e0/P05-solidworks-baseline-a.SLDPRT",
        RootPath
        / "re/solidworks/examples/Single Turbo Dual Overhead Cam V8 - KDP - 2024/COJINETE INFERIOR.SLDPRT",
    ]
    Parts = Survey(
        str(RootPath),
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
def CheckResume(TmpPath: Path) -> None:
    Intake = import_module("GapIntake")
    Atomic = import_module("GapProgress").atomic
    Knowledge = TmpPath / "Knowledge"
    import_module("GapKnowledge").Store(Knowledge).db.close()
    Folder = TmpPath / "Parts"
    Folder.mkdir()
    copyfile(import_module("CheckGapIntake").SOURCE, Folder / "part.SLDPRT")
    State = TmpPath / "Intake"
    Revision = check_output(
        ["git", "rev-parse", "HEAD"], cwd=RootPath, text=True
    ).strip()
    Config = dict(
        folder=str(Folder),
        state=str(State),
        revision=Revision,
        reader=dict(
            root=str(RootPath), revision=Revision, reviewed_rules=str(Knowledge)
        ),
    )
    with Intake.owner(State):
        Intake.refresh(Config, Atomic)
    (Output,) = State.glob("Reads-*/Runs/*/Output/Documents.json")
    (Checkpoint,) = Output.parent.glob("*/StrictRead.json")
    Original = Checkpoint.read_bytes()
    First = loads(Output.read_bytes())["reviewed_roster"]["sha256"]
    with connect(Knowledge / "Knowledge.sqlite3") as Database:
        Value = b"{}"
        Digest = sha256(Value).hexdigest()
        Database.execute("INSERT INTO objects VALUES (?,?)", (Digest, Value))
        Database.execute(
            "INSERT INTO candidates VALUES (?,?,?)", (Digest, "held-rule", "synthetic")
        )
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
