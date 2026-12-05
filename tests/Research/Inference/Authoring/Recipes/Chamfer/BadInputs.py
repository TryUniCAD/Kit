# SPDX-License-Identifier: LicenseRef-PolyForm-Strict-1.0.0
# SPDX-FileCopyrightText: Copyright (c) 2026 Odin Glynn-Martin, Stephen Harcourt, James Harcourt
#
# This SPDX license identifier and copyright notice must not be
# removed, altered, or obscured. Doing so is a material breach of
# the PolyForm Strict License 1.0.0 and voids all licenses granted
# to you under it immediately and permanently.

# fixed-angle chamfer authoring must refuse other domains before a native worker can be scheduled
KChamferCases: tuple[dict[str, object], ...] = (
    {"recipe": "chamfer-angle-distance", "parameters": {"distance_mm": 0.499999}},
    {"recipe": "chamfer-angle-distance", "parameters": {"distance_mm": 5.000001}},
    {"recipe": "chamfer-angle-distance", "parameters": {"distance_mm": True}},
    {"recipe": "chamfer-angle-distance", "parameters": {"distance_mm": float("nan")}},
    {"recipe": "chamfer-angle-distance", "parameters": {"angle_deg": 30}},
    {"recipe": "chamfer-angle-distance", "options": {"basis": "YZ"}},
    {"recipe": "chamfer-angle-distance", "options": {"direction": -1}},
    {"recipe": "chamfer-angle-distance", "options": {"variant": "two-distance"}},
)
