# SPDX-License-Identifier: LicenseRef-PolyForm-Strict-1.0.0
# SPDX-FileCopyrightText: Copyright (c) 2026 Odin Glynn-Martin, Stephen Harcourt, James Harcourt
#
# This SPDX license identifier and copyright notice must not be
# removed, altered, or obscured. Doing so is a material breach of
# the PolyForm Strict License 1.0.0 and voids all licenses granted
# to you under it immediately and permanently.

from json import loads as DecodeJson
from pathlib import Path as FilePath

from tests.Research.Inference.Authoring.Recipes.RunCatalogue import RunCatalogue
from tests.Research.SupervisorClient import KRepoRoot

# the real planner must select only fresh uniform-origin requests and keep each edit dimensionless


def CheckScalePlan(TmpPath: FilePath) -> None:
    CasePath = KRepoRoot / "re/automation/Acceptance/CatalogueScaleBody/Cases.json"
    Process = RunCatalogue(
        TmpPath, "--capture-mode", "qualification", "--authoring-cases", CasePath
    )
    assert Process.returncode == 0, Process.stdout + Process.stderr
    PlanValue = DecodeJson((TmpPath / "Run/AuthoringPlan.json").read_bytes())
    Samples = [Entry["case"] for Entry in PlanValue["samples"].values()]
    assert len(Samples) == 4
    assert {Entry["recipe"] for Entry in Samples} == {"scale-body"}
    assert {Entry["parameters"]["factor"] for Entry in Samples} == {1.25, 2, 2.375, 3}
    assert len({Entry["id"] for Entry in Samples}) == 4
    for Entry in Samples:
        Program = Entry["options"]["program"]
        Factor = Entry["parameters"]["factor"]
        assert Program["operation"]["factor"] == Factor
        assert Program["operation"]["uniform"] is True
        assert Program["operation"]["about"] == "origin"
        assert Program["operation"]["effect"] == "adds"
        assert len(Program["edits"]) == 1
        Edited = Program["edits"][0]
        assert Edited["parameter"] == "factor" and Edited["value"] != Factor
        assert 1.25 <= Edited["value"] <= 3
        assert Edited["program"]["operation"]["factor"] == Edited["value"]
        assert Entry["options"]["variant"] == (
            "units-inch" if Factor == 2.375 else "baseline"
        )
    assert (
        PlanValue["features"]["solidworks"]["family:bodytransform:scale"]["status"]
        == "planned"
    )
    assert not (TmpPath / "Run/Store").exists()
