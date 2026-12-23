# SPDX-License-Identifier: LicenseRef-PolyForm-Strict-1.0.0
# SPDX-FileCopyrightText: Copyright (c) 2026 Odin Glynn-Martin, Stephen Harcourt, James Harcourt
#
# This SPDX license identifier and copyright notice must not be
# removed, altered, or obscured. Doing so is a material breach of
# the PolyForm Strict License 1.0.0 and voids all licenses granted
# to you under it immediately and permanently.

# inward single thickness shells refuse broader domains and incompatible modes before native scheduling
KShellCases: tuple[dict[str, object], ...] = (
    {"recipe": "shell", "parameters": {"thickness_mm": 0.499999}},
    {"recipe": "shell", "parameters": {"thickness_mm": 3.000001}},
    {"recipe": "shell", "parameters": {"thickness_mm": True}},
    {"recipe": "shell", "parameters": {"thickness_mm": float("nan")}},
    {"recipe": "shell", "parameters": {"thickness_mm": float("inf")}},
    {"recipe": "shell", "parameters": {"depth_mm": 10}},
    {"recipe": "shell", "options": {"basis": "YZ"}},
    {"recipe": "shell", "options": {"direction": -1}},
    {"recipe": "shell", "options": {"variant": "outward"}},
    {"recipe": "shell", "options": {"variant": "multiple-thickness"}},
    {"recipe": "shell", "options": {"variant": "through-all"}},
)
