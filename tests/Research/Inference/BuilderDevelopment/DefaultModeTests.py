# SPDX-License-Identifier: LicenseRef-PolyForm-Strict-1.0.0
# SPDX-FileCopyrightText: Copyright (c) 2026 Odin Glynn-Martin, Stephen Harcourt, James Harcourt
#
# This SPDX license identifier and copyright notice must not be
# removed, altered, or obscured. Doing so is a material breach of
# the PolyForm Strict License 1.0.0 and voids all licenses granted
# to you under it immediately and permanently.

from json import loads as DecodeJson
from pathlib import Path as FilePath
from tests.Research.Inference.BuilderDevelopment.RunBuilder import RunBuilder
from tests.Research.Inference.Authoring.Recipes.RecipeTargets import KRecipeTargets
from tests.Research.Inference.Authoring.Recipes.WriteRecipes import WriteRecipes


# adding automatic development must preserve the existing opt out command behavior
def CheckDisabled(TmpPath: FilePath) -> None:
    _ = WriteRecipes(TmpPath)
    Process = RunBuilder(TmpPath, IsAuto=False)
    assert Process.returncode == 0, Process.stdout + Process.stderr
    Campaign = DecodeJson((TmpPath / "Run/Campaign.json").read_bytes())
    ExpectedGroups = [(Feature,) for Feature in KRecipeTargets.values()] + [
        (
            "family:sketchdimensions:linear-dimension",
            "family:sketchlines:corner-rectangle",
        ),
        (
            "family:sketchconics:circle",
            "family:sketchdimensions:diameter-dimension",
        ),
        ("family:extrude:boss-base-extrude",),
        ("family:extrude:cut-extrude",),
        ("family:revolve:boss-base-revolve",),
        ("family:extrude:surface-extrude",),
        ("family:revolve:surface-revolve",),
    ]
    ActualGroups = [
        tuple(sorted(Entry["aliases"])) for Entry in Campaign["entries"].values()
    ]
    assert sorted(ActualGroups) == sorted(ExpectedGroups)
    assert Campaign["unmapped"] == {"solidworks": []}
    for Entry in Campaign["entries"].values():
        NeedsAssistant = Entry["recipe_id"] in {"extrude-surface", "revolve-surface"}
        assert Entry["needs_assistant"] is NeedsAssistant
        assert Entry["status"] == ("needs_assistant" if NeedsAssistant else "pending")
        assert Entry["attempts"] == []
        assert Entry["native_verified"] is False
    assert not (TmpPath / "Run/BuilderJob.json").exists()
    assert not (TmpPath / "Run/ModelBudget.json").exists()
