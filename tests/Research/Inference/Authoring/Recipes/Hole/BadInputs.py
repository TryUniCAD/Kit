# SPDX-License-Identifier: LicenseRef-PolyForm-Strict-1.0.0
# SPDX-FileCopyrightText: Copyright (c) 2026 Odin Glynn-Martin, Stephen Harcourt, James Harcourt
#
# This SPDX license identifier and copyright notice must not be
# removed, altered, or obscured. Doing so is a material breach of
# the PolyForm Strict License 1.0.0 and voids all licenses granted
# to you under it immediately and permanently.

# fixed flat bottom holes must reject other geometry before a native worker can be scheduled
KHoleCases: tuple[dict[str, object], ...] = (
    {"recipe": "hole-simple", "parameters": {"diameter_mm": 3.999999}},
    {"recipe": "hole-simple", "parameters": {"diameter_mm": 8.000001}},
    {"recipe": "hole-simple", "parameters": {"diameter_mm": True}},
    {"recipe": "hole-simple", "parameters": {"diameter_mm": float("nan")}},
    {"recipe": "hole-simple", "parameters": {"depth_mm": 5}},
    {"recipe": "hole-simple", "options": {"basis": "YZ"}},
    {"recipe": "hole-simple", "options": {"direction": -1}},
    {"recipe": "hole-simple", "options": {"variant": "drill-point-118"}},
    {"recipe": "fillet-constant", "options": {"variant": "through-all"}},
    {"recipe": "chamfer-angle-distance", "options": {"variant": "through-all"}},
)
