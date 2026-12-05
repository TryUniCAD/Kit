# SPDX-License-Identifier: LicenseRef-PolyForm-Strict-1.0.0
# SPDX-FileCopyrightText: Copyright (c) 2026 Odin Glynn-Martin, Stephen Harcourt, James Harcourt
#
# This SPDX license identifier and copyright notice must not be
# removed, altered, or obscured. Doing so is a material breach of
# the PolyForm Strict License 1.0.0 and voids all licenses granted
# to you under it immediately and permanently.

from pathlib import Path

# native scripts must use the same source tree whose evidence the controller admitted
KFusionRoot = Path(__file__).resolve().parents[5]

# each executable dependency remains pinned separately from sealed historical capture sources
KFusionInputs = {
    "tool": "re/automation/CaptureTools/Catalogue/Fusion/CaptureFusion.py",
    "batch": "re/automation/CaptureTools/Catalogue/Fusion/FusionBatch.py",
    "cases": "re/automation/CaptureTools/Catalogue/Fusion/FusionCases.py",
    "parameters": "re/automation/CaptureTools/Catalogue/Fusion/FusionParams.py",
    "expected": "re/automation/CaptureTools/Catalogue/Fusion/FusionExpected.py",
    "builder": "re/automation/CaptureTools/Catalogue/Fusion/BuildFusion.py",
    "check": "re/automation/CaptureTools/Catalogue/Fusion/CheckFusion.py",
    "reading": "re/automation/CaptureTools/Catalogue/Fusion/CheckReading.py",
    "sketch": "re/automation/CaptureTools/Catalogue/Fusion/FusionSketch.py",
    "inputs": "re/automation/CaptureTools/Catalogue/Fusion/FusionInputs.py",
    "plan": "re/automation/CaptureTools/Catalogue/Fusion/ReadFusionPlan.py",
    "phase": "re/automation/CaptureTools/Catalogue/Fusion/FusionPhase.py",
    "readback": "re/automation/CaptureTools/Catalogue/Fusion/FusionReadback.py",
    "edits": "re/automation/CaptureTools/Catalogue/Fusion/FusionEdits.py",
    "verify": "re/automation/CaptureTools/Catalogue/Fusion/VerifyReport.py",
    "helper": "re/automation/PairedCaptures/FusionCapture.py",
    "bindings": "re/automation/PairedCaptures/FusionBindings.py",
    "fresh_process": "re/automation/PairedCaptures/FusionFreshProcess.py",
    "recipe_fusionrecipes": "re/automation/CaptureTools/Catalogue/Fusion/FusionRecipes.py",
    "recipe_compilefusion": "re/automation/CaptureTools/Catalogue/Fusion/CompileFusion.py",
    "recipe_fusioncalls": "re/automation/CaptureTools/Catalogue/Fusion/FusionCalls.py",
    "recipe_fusionseed": "re/automation/CaptureTools/Catalogue/Fusion/FusionSeed.py",
    "recipe_fusionhole": "re/automation/CaptureTools/Catalogue/Fusion/FusionHole.py",
    "recipe_fusionpatterns": "re/automation/CaptureTools/Catalogue/Fusion/FusionPatterns.py",
    "recipe_fusiontransforms": "re/automation/CaptureTools/Catalogue/Fusion/FusionTransforms.py",
    "recipe_fusionchamfer": "re/automation/CaptureTools/Catalogue/Fusion/FusionChamfer.py",
    "recipe_buildrecipe": "re/automation/CaptureTools/Catalogue/Fusion/BuildRecipe.py",
    "recipe_expectrecipe": "re/automation/CaptureTools/Catalogue/Fusion/ExpectRecipe.py",
    "recipe_readrecipe": "re/automation/CaptureTools/Catalogue/Fusion/ReadRecipe.py",
    "recipe_checkrecipe": "re/automation/CaptureTools/Catalogue/Fusion/CheckRecipe.py",
    "written_recipes": "re/automation/FeatureRecipeSpecs.json",
    "control": "re/Fusion/Study/thinextrudes-c1632bcb5efe/ordinary_rectangle_control.f3d",
}

# scope separation prevents ordinary fixed capture receipts from admitting parameterized cases
KFusionScope = "catalogue-parametric-fusion"
