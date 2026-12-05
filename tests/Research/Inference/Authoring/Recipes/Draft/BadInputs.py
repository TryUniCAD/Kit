# SPDX-License-Identifier: LicenseRef-PolyForm-Strict-1.0.0
# SPDX-FileCopyrightText: Copyright (c) 2026 Odin Glynn-Martin, Stephen Harcourt, James Harcourt
#
# This SPDX license identifier and copyright notice must not be
# removed, altered, or obscured. Doing so is a material breach of
# the PolyForm Strict License 1.0.0 and voids all licenses granted
# to you under it immediately and permanently.


# only bounded positive angles and explicit qualification variants may reach a native process
KDraftCases: tuple[dict[str, object], ...] = (
    {"recipe": "draft-neutral", "parameters": {"angle_deg": True}},
    {"recipe": "draft-neutral", "parameters": {"angle_deg": 0}},
    {"recipe": "draft-neutral", "parameters": {"angle_deg": 10.001}},
    {"recipe": "draft-neutral", "parameters": {"angle_deg": float("nan")}},
    {"recipe": "draft-neutral", "parameters": {"angle_deg": float("inf")}},
    {"recipe": "draft-neutral", "parameters": {"unexpected": 5}},
    {"recipe": "draft-neutral", "options": {"variant": "outward"}},
    {"recipe": "draft-neutral", "options": {"variant": "tangent-propagation"}},
    {"recipe": "draft-neutral", "options": {"basis": "YZ"}},
    {"recipe": "draft-neutral", "options": {"direction": -1}},
)
