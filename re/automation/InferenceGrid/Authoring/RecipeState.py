# SPDX-License-Identifier: MIT
from InferenceGrid.Authoring.ReadCases import KRecipeModes
from InferenceGrid.Authoring.RecipeAccess import CanBuildRecipe
from InferenceGrid.FeatureSpecs import SpecFor


# reserved evidence modes must remain distinguishable from missing native builders
def RecipeState(Application, FeatureKey, ModeValue):
    Written = SpecFor(FeatureKey)
    if Written is not None and FeatureKey in Written.get("entries", {}).get(Application, ()):
        RecipeKey = Written.get("pair_recipe")
        Modes = [
            CaptureMode
            for CaptureMode in KRecipeModes
            if (
                RecipeKey is not None and RecipeKey in KRecipeModes[CaptureMode]
            ) or (
                RecipeKey is None and CanBuildRecipe(Application, Written, CaptureMode)
            )
        ]
        if Modes and ModeValue not in Modes:
            return {
                "status": "authoring_mode_unselected",
                "available_capture_modes": Modes,
            }
    return {"status": "authoring_recipe_unavailable"}
