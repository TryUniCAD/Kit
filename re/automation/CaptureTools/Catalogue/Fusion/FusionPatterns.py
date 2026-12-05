# SPDX-License-Identifier: LicenseRef-PolyForm-Strict-1.0.0
# SPDX-FileCopyrightText: Copyright (c) 2026 Odin Glynn-Martin, Stephen Harcourt, James Harcourt
#
# This SPDX license identifier and copyright notice must not be
# removed, altered, or obscured. Doing so is a material breach of
# the PolyForm Strict License 1.0.0 and voids all licenses granted
# to you under it immediately and permanently.

from CaptureTools.Catalogue.Fusion.FusionHole import BuildHole
from CaptureTools.Catalogue.Fusion.FusionSeed import SeedCircle, SeedExtrude


def LinearRecipe(Calls, Root, Seed):
    Sketch, Diameter = SeedCircle(
        Calls, Root, Seed.endFaces.item(0), [5, 10, 10], 6, "PatternProfile"
    )
    Calls.Set(Diameter, "name", "pattern_diameter_mm")
    Profiles = [
        Sketch.profiles.item(Index)
        for Index in range(Sketch.profiles.count)
        if Sketch.profiles.item(Index).profileLoops.count == 1
        and Sketch.profiles.item(Index).profileLoops.item(0).profileCurves.count == 1
        and Calls.Fusion.SketchCircle.cast(
            Sketch.profiles.item(Index)
            .profileLoops.item(0)
            .profileCurves.item(0)
            .sketchEntity
        )
        is not None
    ]
    if len(Profiles) != 1:
        raise RuntimeError("fusion pattern seed requires one isolated circular profile")
    Boss = SeedExtrude(
        Calls,
        Root,
        Profiles[0],
        "5 mm",
        Calls.Fusion.FeatureOperations.JoinFeatureOperation,
        "PatternSeed",
    )
    Features = Root.features.rectangularPatternFeatures
    Input = Calls.Call(
        "RectangularPatternFeatures.createInput",
        Features.createInput,
        Calls.Collection(Boss),
        Root.xConstructionAxis,
        Calls.Value("count"),
        Calls.Value("15 mm"),
        Calls.Fusion.PatternDistanceType.SpacingPatternDistanceType,
    )
    Calls.Set(
        Input,
        "patternComputeOption",
        Calls.Fusion.PatternComputeOptions.AdjustPatternCompute,
    )
    Calls.Set(Input, "isSymmetricInDirectionOne", False)
    Calls.Call(
        "RectangularPatternFeatureInput.setDirectionTwo",
        Input.setDirectionTwo,
        Root.yConstructionAxis,
        Calls.Value("1"),
        Calls.Value("15 mm"),
    )
    Calls.Set(Input, "isSymmetricInDirectionTwo", False)
    return Calls.Call("RectangularPatternFeatures.add", Features.add, Input)


def CircularRecipe(Calls, Root, Seed):
    Hole = BuildHole(
        Calls, Root, Seed.endFaces.item(0), "4 mm", "10 mm", [6, 0, 10], Through=True
    )
    Calls.Set(Hole, "name", "PatternSeed")
    Features = Root.features.circularPatternFeatures
    Input = Calls.Call(
        "CircularPatternFeatures.createInput",
        Features.createInput,
        Calls.Collection(Hole),
        Root.zConstructionAxis,
    )
    Calls.Set(Input, "quantity", Calls.Value("count"))
    Calls.Set(Input, "totalAngle", Calls.Value("360 deg"))
    Calls.Set(Input, "isSymmetric", False)
    Calls.Set(
        Input,
        "patternComputeOption",
        Calls.Fusion.PatternComputeOptions.IdenticalPatternCompute,
    )
    return Calls.Call("CircularPatternFeatures.add", Features.add, Input)
