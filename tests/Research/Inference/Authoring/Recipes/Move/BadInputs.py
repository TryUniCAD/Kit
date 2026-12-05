# SPDX-License-Identifier: LicenseRef-PolyForm-Strict-1.0.0
# SPDX-FileCopyrightText: Copyright (c) 2026 Odin Glynn-Martin, Stephen Harcourt, James Harcourt
#
# This SPDX license identifier and copyright notice must not be
# removed, altered, or obscured. Doing so is a material breach of
# the PolyForm Strict License 1.0.0 and voids all licenses granted
# to you under it immediately and permanently.

# translation authoring cannot silently broaden to rotations copies other axes or wider numeric domains
KMoveCases: tuple[dict[str, object], ...] = (
    {"recipe": "move-body", "parameters": {"dx_mm": 4.999999}},
    {"recipe": "move-body", "parameters": {"dx_mm": 20.000001}},
    {"recipe": "move-body", "parameters": {"dx_mm": 0}},
    {"recipe": "move-body", "parameters": {"dx_mm": -10}},
    {"recipe": "move-body", "parameters": {"dx_mm": True}},
    {"recipe": "move-body", "parameters": {"dx_mm": float("nan")}},
    {"recipe": "move-body", "parameters": {"dx_mm": float("inf")}},
    {"recipe": "move-body", "parameters": {"dy_mm": 10}},
    {"recipe": "move-body", "parameters": {"rotation_deg": 90}},
    {"recipe": "move-body", "parameters": {"copy": True}},
    {"recipe": "move-body", "options": {"basis": "YZ"}},
    {"recipe": "move-body", "options": {"direction": -1}},
    {"recipe": "move-body", "options": {"variant": "rotation-z-90"}},
)
