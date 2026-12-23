# SPDX-License-Identifier: LicenseRef-PolyForm-Strict-1.0.0
# SPDX-FileCopyrightText: Copyright (c) 2026 Odin Glynn-Martin, Stephen Harcourt, James Harcourt
#
# This SPDX license identifier and copyright notice must not be
# removed, altered, or obscured. Doing so is a material breach of
# the PolyForm Strict License 1.0.0 and voids all licenses granted
# to you under it immediately and permanently.

# unsupported bounded fillet controls must refuse before any native request is admitted
KFilletCases: tuple[dict[str, object], ...] = (
    {"recipe": "fillet-constant", "parameters": {"radius_mm": 0.499999}},
    {"recipe": "fillet-constant", "parameters": {"radius_mm": 5.000001}},
    {"recipe": "fillet-constant", "parameters": {"radius_mm": True}},
    {"recipe": "fillet-constant", "parameters": {"radius_mm": float("nan")}},
    {"recipe": "fillet-constant", "options": {"basis": "YZ"}},
    {"recipe": "fillet-constant", "options": {"direction": -1}},
    {
        "recipe": "fillet-constant",
        "options": {"variant": "curvature-continuous-profile"},
    },
    {"recipe": "extrude-midplane", "options": {"variant": "tangent-chain-off"}},
)
