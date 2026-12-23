# SPDX-License-Identifier: LicenseRef-PolyForm-Strict-1.0.0
# SPDX-FileCopyrightText: Copyright (c) 2026 Odin Glynn-Martin, Stephen Harcourt, James Harcourt
#
# This SPDX license identifier and copyright notice must not be
# removed, altered, or obscured. Doing so is a material breach of
# the PolyForm Strict License 1.0.0 and voids all licenses granted
# to you under it immediately and permanently.

from json import dumps

from CaptureTools.Catalogue.Fusion.CompileFusion import CompileFusion, RecipeUnit
from CaptureTools.Catalogue.Fusion.FusionCalls import FusionCalls
from CaptureTools.Catalogue.Fusion.FusionChamfer import ChamferRecipe
from CaptureTools.Catalogue.Fusion.FusionHole import HoleRecipe
from CaptureTools.Catalogue.Fusion.FusionPatterns import CircularRecipe, LinearRecipe
from CaptureTools.Catalogue.Fusion.FusionSeed import BuildSeed
from CaptureTools.Catalogue.Fusion.FusionTransforms import (
    MirrorRecipe,
    MoveRecipe,
    OffsetRecipe,
    ScaleRecipe,
)

KFusionBuilders = {
    "hole-simple": HoleRecipe,
    "chamfer-distance-distance": ChamferRecipe,
    "pattern-linear": LinearRecipe,
    "pattern-circular": CircularRecipe,
    "mirror-body": MirrorRecipe,
    "move-body": MoveRecipe,
    "scale-body": ScaleRecipe,
    "offset-face": OffsetRecipe,
}


def BuildRecipe(Helper, Application, Case):
    Normal = CompileFusion(Case)
    Calls = FusionCalls(Helper)
    try:
        Document, Design, Root, Seed = BuildSeed(Calls, Application, Normal)
        for Name, Value in Normal["parameters"].items():
            if Name == "seed_width_mm":
                continue
            Unit = RecipeUnit(Normal, Name)
            Calls.Call(
                "UserParameters.add",
                Design.userParameters.add,
                Name,
                Calls.Value(f"{Value:.17g} {Unit}".strip()),
                Unit,
                "",
            )
        Feature = KFusionBuilders[Normal["recipe"]](Calls, Root, Seed)
        Calls.Set(Feature, "name", "RecipeFeature")
        if (
            Feature.objectType.split("::")[-1]
            != Normal["options"]["program"]["feature_type"]
            or not Feature.isParametric
        ):
            raise RuntimeError(
                "fusion authored a different or nonparametric feature type"
            )
        if Design.computeAll() is not True:
            raise RuntimeError("fusion refused recipe recomputation")
        Attribute = Document.attributes.add(
            "KitCapture",
            "AuthoringCalls",
            dumps(Calls.Trace, sort_keys=True, allow_nan=False),
        )
        if Attribute is None:
            raise RuntimeError("fusion did not persist its authoring call ledger")
        return Document
    except Exception as Error:
        raise RuntimeError(
            "fusion recipe authoring failed "
            + dumps(
                {"recipe": Normal, "api_calls": Calls.Trace, "error": str(Error)},
                sort_keys=True,
                allow_nan=False,
            )
        ) from Error
