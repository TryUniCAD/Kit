# SPDX-License-Identifier: LicenseRef-PolyForm-Strict-1.0.0
# SPDX-FileCopyrightText: Copyright (c) 2026 Odin Glynn-Martin, Stephen Harcourt, James Harcourt
#
# This SPDX license identifier and copyright notice must not be
# removed, altered, or obscured. Doing so is a material breach of
# the PolyForm Strict License 1.0.0 and voids all licenses granted
# to you under it immediately and permanently.


def BuildHole(Calls, Root, Face, Diameter, Depth, Position, Through=False):
    Features = Root.features.holeFeatures
    Input = Calls.Call(
        "HoleFeatures.createSimpleInput",
        Features.createSimpleInput,
        Calls.Value(Diameter),
    )
    Calls.Call(
        "HoleFeatureInput.setPositionByPoint",
        Input.setPositionByPoint,
        Face,
        Calls.Point(*Position),
    )
    Calls.Set(Input, "isDefaultDirection", True)
    Calls.Set(Input, "tipAngle", Calls.Value("180 deg"))
    Calls.Set(Input, "participantBodies", [Face.body])
    if Through:
        Calls.Call(
            "HoleFeatureInput.setAllExtent",
            Input.setAllExtent,
            Calls.Fusion.ExtentDirections.PositiveExtentDirection,
        )
    else:
        Calls.Call(
            "HoleFeatureInput.setDistanceExtent",
            Input.setDistanceExtent,
            Calls.Value(Depth),
        )
    return Calls.Call("HoleFeatures.add", Features.add, Input)


def HoleRecipe(Calls, Root, Seed):
    return BuildHole(
        Calls, Root, Seed.endFaces.item(0), "diameter_mm", "hole_depth_mm", [10, 10, 10]
    )
