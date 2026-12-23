# SPDX-License-Identifier: LicenseRef-PolyForm-Strict-1.0.0
# SPDX-FileCopyrightText: Copyright (c) 2026 Odin Glynn-Martin, Stephen Harcourt, James Harcourt
#
# This SPDX license identifier and copyright notice must not be
# removed, altered, or obscured. Doing so is a material breach of
# the PolyForm Strict License 1.0.0 and voids all licenses granted
# to you under it immediately and permanently.

from CaptureTools.Catalogue.Recipes.RecipeRegistry import KRecipeBuilders
from CaptureTools.Catalogue.Fusion.FusionRecipes import KFusionRecipes


# written instructions cannot grant execution without an explicit application and evidence mode binding
def CanBuildRecipe(Application, Written, ModeValue):
    if Written is None or not Written.get("entries", {}).get(Application):
        return False
    if Application == "fusion" and Written["id"] in KFusionRecipes:
        return KFusionRecipes[Written["id"]]["mode"] == ModeValue
    Builder = KRecipeBuilders.get(Written["id"])
    return (
        Builder is not None
        and Application in Builder["applications"]
        and ModeValue in Builder["modes"]
    )
