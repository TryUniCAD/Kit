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


# the real planner must preserve four explicit angle controls without scheduling unsupported modes or native work
def CheckDraftPlan(TmpPath: FilePath) -> None:
    CasePath = KRepoRoot / "re/automation/Acceptance/CatalogueNeutralDraft/Cases.json"
    Process = RunCatalogue(
        TmpPath, "--capture-mode", "qualification", "--authoring-cases", str(CasePath)
    )
    assert Process.returncode == 0, Process.stdout + Process.stderr
    Plan = DecodeJson((TmpPath / "Run/AuthoringPlan.json").read_bytes())
    Cases = [Entry["case"] for Entry in Plan["samples"].values()]
    assert len(Cases) == 4
    assert {Case["recipe"] for Case in Cases} == {"draft-neutral"}
    assert {Case["parameters"]["angle_deg"] for Case in Cases} == {1, 5, 7.25, 10}
    assert (
        next(Case for Case in Cases if Case["parameters"]["angle_deg"] == 7.25)[
            "options"
        ]["variant"]
        == "units-inch"
    )
    assert all(
        Case["options"]["program"]["operation"]["inward"] is True for Case in Cases
    )
    assert not (TmpPath / "Run/Store").exists()
