# SPDX-License-Identifier: LicenseRef-PolyForm-Strict-1.0.0
# SPDX-FileCopyrightText: Copyright (c) 2026 Odin Glynn-Martin, Stephen Harcourt, James Harcourt
#
# This SPDX license identifier and copyright notice must not be
# removed, altered, or obscured. Doing so is a material breach of
# the PolyForm Strict License 1.0.0 and voids all licenses granted
# to you under it immediately and permanently.

from math import pi

from CaptureTools.Catalogue.Fusion.CompileFusion import CompileFusion


def ExpectRecipe(Case):
    Normal = CompileFusion(Case)
    Recipe, Values = Normal["recipe"], Normal["parameters"]
    Volume, Center, Bodies = 8000.0, [20.0, 10.0, 5.0], 1
    Bounds = [[0.0, 0.0, 0.0], [40.0, 20.0, 10.0]]
    Parts = [{"volume_mm3": Volume, "bounds_mm": Bounds}]
    if Recipe == "hole-simple":
        Removed = pi * (Values["diameter_mm"] / 2) ** 2 * Values["hole_depth_mm"]
        RemovedCenter = [10.0, 10.0, 10 - Values["hole_depth_mm"] / 2]
    elif Recipe == "chamfer-distance-distance":
        Removed = Values["distance_x_mm"] * Values["distance_y_mm"] * 5
        RemovedCenter = [
            40 - Values["distance_x_mm"] / 3,
            20 - Values["distance_y_mm"] / 3,
            5.0,
        ]
    elif Recipe == "pattern-linear":
        Count = int(Values["count"])
        Added = Count * pi * 9 * 5
        Center = [
            (8000 * 20 + Added * (5 + 15 * (Count - 1) / 2)) / (8000 + Added),
            10.0,
            (8000 * 5 + Added * 12.5) / (8000 + Added),
        ]
        Volume += Added
        Bounds = [[0.0, 0.0, 0.0], [40.0, 20.0, 15.0]]
    elif Recipe == "pattern-circular":
        Count = int(Values["count"])
        Volume = 1000 * pi - Count * 40 * pi
        Center = [0.0, 0.0, 5.0]
        Bounds = [[-10.0, -10.0, 0.0], [10.0, 10.0, 10.0]]
    elif Recipe == "mirror-body":
        Width = Values["seed_width_mm"]
        Volume, Center, Bodies = Width * 20 * 10 * 2, [0.0, 10.0, 5.0], 2
        Bounds = [[-Width, 0.0, 0.0], [Width, 20.0, 10.0]]
        Parts = [
            {
                "volume_mm3": Width * 200,
                "bounds_mm": [[0.0, 0.0, 0.0], [Width, 20.0, 10.0]],
            },
            {
                "volume_mm3": Width * 200,
                "bounds_mm": [[-Width, 0.0, 0.0], [0.0, 20.0, 10.0]],
            },
        ]
    elif Recipe == "move-body":
        Delta = Values["dx_mm"]
        Center[0] += Delta
        Bounds = [[Delta, 0.0, 0.0], [Delta + 40, 20.0, 10.0]]
    elif Recipe == "scale-body":
        Factor = Values["scale_factor"]
        Volume *= Factor**3
        Center = [Value * Factor for Value in Center]
        Bounds = [[0.0, 0.0, 0.0], [40 * Factor, 20 * Factor, 10 * Factor]]
    elif Recipe == "offset-face":
        Height = 10 + Values["distance_mm"]
        Volume = 40 * 20 * Height
        Center[2] = Height / 2
        Bounds = [[0.0, 0.0, 0.0], [40.0, 20.0, Height]]
    else:
        raise ValueError("fusion recipe has no independent mass expectation")
    if Recipe in ("hole-simple", "chamfer-distance-distance"):
        Center = [
            (8000 * Original - Removed * Cut) / (8000 - Removed)
            for Original, Cut in zip(Center, RemovedCenter, strict=True)
        ]
        Volume -= Removed
    if Bodies == 1:
        Parts = [{"volume_mm3": Volume, "bounds_mm": Bounds}]
    return {
        "body_count": Bodies,
        "volume_mm3": Volume,
        "center_of_mass_mm": Center,
        "bounds_mm": Bounds,
        "bodies": Parts,
    }
