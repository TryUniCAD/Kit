# SPDX-License-Identifier: LicenseRef-PolyForm-Strict-1.0.0
# SPDX-FileCopyrightText: Copyright (c) 2026 Odin Glynn-Martin, Stephen Harcourt, James Harcourt
#
# This SPDX license identifier and copyright notice must not be
# removed, altered, or obscured. Doing so is a material breach of
# the PolyForm Strict License 1.0.0 and voids all licenses granted
# to you under it immediately and permanently.

# placement is predicted from the authored translation independently of the vendor body transform

def ExpectedMove(Program):
    Seed = Program["seed"]
    Distance = Program["operation"]["dx_mm"]
    Width, Depth, Height = (Seed[Name] for Name in ("width_mm", "depth_mm", "height_mm"))
    return {
        "body_count": 1,
        "volume_mm3": Width * Depth * Height,
        "center_of_mass_mm": [Distance + Width / 2, Depth / 2, Height / 2],
        "bounds_mm": [[Distance, 0.0, 0.0], [Distance + Width, Depth, Height]],
    }
