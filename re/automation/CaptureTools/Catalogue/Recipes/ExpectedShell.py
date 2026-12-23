# SPDX-License-Identifier: LicenseRef-PolyForm-Strict-1.0.0
# SPDX-FileCopyrightText: Copyright (c) 2026 Odin Glynn-Martin, Stephen Harcourt, James Harcourt
#
# This SPDX license identifier and copyright notice must not be
# removed, altered, or obscured. Doing so is a material breach of
# the PolyForm Strict License 1.0.0 and voids all licenses granted
# to you under it immediately and permanently.

# the cavity prism starts one wall thickness above the seed bottom and opens at the unchanged top

def ExpectedShell(Program):
    Seed = Program["seed"]
    Wall = Program["operation"]["thickness_mm"]
    Width, Depth, Height = (Seed[Name] for Name in ("width_mm", "depth_mm", "height_mm"))
    Original = Width * Depth * Height
    Removed = (Width - 2 * Wall) * (Depth - 2 * Wall) * (Height - Wall)
    Volume = Original - Removed
    return {
        "body_count": 1,
        "volume_mm3": Volume,
        "center_of_mass_mm": [Width / 2, Depth / 2, (Original * Height / 2 - Removed * (Height + Wall) / 2) / Volume],
        "bounds_mm": [[0.0, 0.0, 0.0], [Width, Depth, Height]],
    }
