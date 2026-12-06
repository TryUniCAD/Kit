# SPDX-License-Identifier: LicenseRef-PolyForm-Strict-1.0.0
# SPDX-FileCopyrightText: Copyright (c) 2026 Odin Glynn-Martin, Stephen Harcourt, James Harcourt
#
# This SPDX license identifier and copyright notice must not be
# removed, altered, or obscured. Doing so is a material breach of
# the PolyForm Strict License 1.0.0 and voids all licenses granted
# to you under it immediately and permanently.

# origin scaling transforms each coordinate by the authored factor and volume by its cube

def ExpectedScale(Program):
    Seed = Program["seed"]
    Factor = Program["operation"]["factor"]
    Extents = [Seed[Name] * Factor for Name in ("width_mm", "depth_mm", "height_mm")]
    return {
        "body_count": 1,
        "volume_mm3": Seed["width_mm"] * Seed["depth_mm"] * Seed["height_mm"] * Factor ** 3,
        "center_of_mass_mm": [Value / 2 for Value in Extents],
        "bounds_mm": [[0.0, 0.0, 0.0], Extents],
    }
