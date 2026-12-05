# SPDX-License-Identifier: LicenseRef-PolyForm-Strict-1.0.0
# SPDX-FileCopyrightText: Copyright (c) 2026 Odin Glynn-Martin, Stephen Harcourt, James Harcourt
#
# This SPDX license identifier and copyright notice must not be
# removed, altered, or obscured. Doing so is a material breach of
# the PolyForm Strict License 1.0.0 and voids all licenses granted
# to you under it immediately and permanently.

# triangular-prism removal supplies independent material moments for the written fixed-angle edge operation
def ExpectedChamfer(Program):
    Seed = Program["seed"]
    Width, Depth, Height = Seed["width_mm"], Seed["depth_mm"], Seed["height_mm"]
    Distance = Program["operation"]["distance_mm"]
    BlockVolume = Width * Depth * Height
    Removed = Distance**2 * Height / 2
    Volume = BlockVolume - Removed
    return {
        "body_count": 1,
        "volume_mm3": Volume,
        "center_of_mass_mm": [
            (BlockVolume * Width / 2 - Removed * (Width - Distance / 3)) / Volume,
            (BlockVolume * Depth / 2 - Removed * (Depth - Distance / 3)) / Volume,
            Height / 2,
        ],
        "bounds_mm": [[0.0, 0.0, 0.0], [Width, Depth, Height]],
    }
