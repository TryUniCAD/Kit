# SPDX-License-Identifier: LicenseRef-PolyForm-Strict-1.0.0
# SPDX-FileCopyrightText: Copyright (c) 2026 Odin Glynn-Martin, Stephen Harcourt, James Harcourt
#
# This SPDX license identifier and copyright notice must not be
# removed, altered, or obscured. Doing so is a material breach of
# the PolyForm Strict License 1.0.0 and voids all licenses granted
# to you under it immediately and permanently.


def MirrorRecipe(Calls, Root, Seed):
    Features = Root.features.mirrorFeatures
    Input = Calls.Call(
        "MirrorFeatures.createInput",
        Features.createInput,
        Calls.Collection(Root.bRepBodies.item(0)),
        Root.yZConstructionPlane,
    )
    Calls.Set(Input, "isCombine", False)
    return Calls.Call("MirrorFeatures.add", Features.add, Input)


def MoveRecipe(Calls, Root, Seed):
    Features = Root.features.moveFeatures
    Input = Calls.Call(
        "MoveFeatures.createInput2",
        Features.createInput2,
        Calls.Collection(Root.bRepBodies.item(0)),
    )
    Calls.Call(
        "MoveFeatureInput.defineAsTranslateXYZ",
        Input.defineAsTranslateXYZ,
        Calls.Value("dx_mm"),
        Calls.Value("0 mm"),
        Calls.Value("0 mm"),
        True,
    )
    return Calls.Call("MoveFeatures.add", Features.add, Input)


def ScaleRecipe(Calls, Root, Seed):
    Features = Root.features.scaleFeatures
    Factor = Calls.Call(
        "UserParameters.itemByName",
        Root.parentDesign.userParameters.itemByName,
        "scale_factor",
    )
    Input = Calls.Call(
        "ScaleFeatures.createInput",
        Features.createInput,
        Calls.Collection(Root.bRepBodies.item(0)),
        Root.originConstructionPoint,
        Calls.Call(
            "ValueInput.createByReal", Calls.Core.ValueInput.createByReal, Factor.value
        ),
    )
    Feature = Calls.Call("ScaleFeatures.add", Features.add, Input)
    Calls.Set(Feature.scaleFactor, "expression", "scale_factor")
    return Feature


def OffsetRecipe(Calls, Root, Seed):
    Features = Root.features.offsetFacesFeatures
    Input = Calls.Call(
        "OffsetFacesFeatures.createInput",
        Features.createInput,
        [Seed.endFaces.item(0)],
        Calls.Value("distance_mm"),
    )
    return Calls.Call("OffsetFacesFeatures.add", Features.add, Input)
