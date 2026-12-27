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


# the real planner must preserve four explicit width controls without scheduling unsupported modes or native work
def CheckMirrorPlan(TmpPath: FilePath) -> None:
    CasePath = KRepoRoot / "re/automation/Acceptance/CatalogueMirrorBody/Cases.json"
    Process = RunCatalogue(
        TmpPath, "--capture-mode", "qualification", "--authoring-cases", str(CasePath)
    )
    assert Process.returncode == 0, Process.stdout + Process.stderr
    PlanValue = DecodeJson((TmpPath / "Run/AuthoringPlan.json").read_bytes())
    Cases = [Entry["case"] for Entry in PlanValue["samples"].values()]
    assert len(Cases) == 4
    assert {CaseValue["recipe"] for CaseValue in Cases} == {"mirror-body"}
    assert {CaseValue["parameters"]["seed_width_mm"] for CaseValue in Cases} == {
        32,
        40,
        43.5,
        48,
    }
    assert (
        next(
            CaseValue
            for CaseValue in Cases
            if CaseValue["parameters"]["seed_width_mm"] == 43.5
        )["options"]["variant"]
        == "units-inch"
    )
    assert all(
        CaseValue["options"]["program"]["operation"]["merge_result"] == 0
        for CaseValue in Cases
    )
    assert not (TmpPath / "Run/Store").exists()
