# SPDX-License-Identifier: LicenseRef-PolyForm-Strict-1.0.0
# SPDX-FileCopyrightText: Copyright (c) 2026 Odin Glynn-Martin, Stephen Harcourt, James Harcourt
#
# This SPDX license identifier and copyright notice must not be
# removed, altered, or obscured. Doing so is a material breach of
# the PolyForm Strict License 1.0.0 and voids all licenses granted
# to you under it immediately and permanently.


from math import radians, tan


# integrating shrinking rectangular sections yields volume and the first vertical moment without native geometry
def ExpectedDraft(Program):
    Width, Depth, Height = (Program["seed"][Name] for Name in ("width_mm", "depth_mm", "height_mm"))
    Slope = tan(radians(Program["operation"]["angle_deg"]))
    Volume = Width * Depth * Height - Slope * (Width + Depth) * Height**2 + 4 * Slope**2 * Height**3 / 3
    Moment = Width * Depth * Height**2 / 2 - 2 * Slope * (Width + Depth) * Height**3 / 3 + Slope**2 * Height**4
    return {"body_count": 1, "volume_mm3": Volume,
        "center_of_mass_mm": [Width / 2, Depth / 2, Moment / Volume],
        "bounds_mm": [[0.0, 0.0, 0.0], [Width, Depth, Height]]}
