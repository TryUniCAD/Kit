# SPDX-License-Identifier: LicenseRef-PolyForm-Strict-1.0.0
# SPDX-FileCopyrightText: Copyright (c) 2026 Odin Glynn-Martin, Stephen Harcourt, James Harcourt
#
# This SPDX license identifier and copyright notice must not be
# removed, altered, or obscured. Doing so is a material breach of
# the PolyForm Strict License 1.0.0 and voids all licenses granted
# to you under it immediately and permanently.

from math import pi


# square minus quarter-disc moments independently predict the material removed from the seed corner
def ExpectedFillet(Program):
    Seed = Program["seed"]
    Width, Depth, Height = Seed["width_mm"], Seed["depth_mm"], Seed["height_mm"]
    Radius = Program["operation"]["radius_mm"]
    BlockVolume = Width * Depth * Height
    Removed = Radius**2 * (1 - pi / 4) * Height
    Volume = BlockVolume - Removed
    CornerShift = Radius * (pi / 4 - 5 / 6) / (1 - pi / 4)
    return {
        "body_count": 1,
        "volume_mm3": Volume,
        "center_of_mass_mm": [
            (BlockVolume * Width / 2 - Removed * (Width + CornerShift)) / Volume,
            (BlockVolume * Depth / 2 - Removed * (Depth + CornerShift)) / Volume,
            Height / 2,
        ],
        "bounds_mm": [[0.0, 0.0, 0.0], [Width, Depth, Height]],
    }
