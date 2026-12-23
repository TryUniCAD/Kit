# SPDX-License-Identifier: LicenseRef-PolyForm-Strict-1.0.0
# SPDX-FileCopyrightText: Copyright (c) 2026 Odin Glynn-Martin, Stephen Harcourt, James Harcourt
#
# This SPDX license identifier and copyright notice must not be
# removed, altered, or obscured. Doing so is a material breach of
# the PolyForm Strict License 1.0.0 and voids all licenses granted
# to you under it immediately and permanently.


# unsupported mirror inputs fail at a fresh recipe process boundary before any application can start
KMirrorCases: tuple[dict[str, object], ...] = (
    {"recipe": "mirror-body", "parameters": {"seed_width_mm": 31}},
    {"recipe": "mirror-body", "parameters": {"seed_width_mm": 49}},
    {"recipe": "mirror-body", "parameters": {"seed_width_mm": True}},
    {"recipe": "mirror-body", "parameters": {"seed_width_mm": float("nan")}},
    {"recipe": "mirror-body", "parameters": {"seed_width_mm": float("inf")}},
    {"recipe": "mirror-body", "parameters": {"seed_width_mm": "40"}},
    {"recipe": "mirror-body", "parameters": {"merge": 1}},
    {"recipe": "mirror-body", "options": {"basis": "YZ"}},
    {"recipe": "mirror-body", "options": {"direction": -1}},
    {"recipe": "mirror-body", "options": {"variant": "merge-result"}},
    {"recipe": "mirror-body", "options": {"variant": "feature-mirror"}},
)
