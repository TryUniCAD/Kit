# SPDX-License-Identifier: LicenseRef-PolyForm-Strict-1.0.0
# SPDX-FileCopyrightText: Copyright (c) 2026 Odin Glynn-Martin, Stephen Harcourt, James Harcourt
#
# This SPDX license identifier and copyright notice must not be
# removed, altered, or obscured. Doing so is a material breach of
# the PolyForm Strict License 1.0.0 and voids all licenses granted
# to you under it immediately and permanently.

# only finite uniform enlargement about the origin is scheduled for qualification
KScaleCases: tuple[dict[str, object], ...] = (
    {"recipe": "scale-body", "parameters": {"factor": 1.249999}},
    {"recipe": "scale-body", "parameters": {"factor": 3.000001}},
    {"recipe": "scale-body", "parameters": {"factor": 1}},
    {"recipe": "scale-body", "parameters": {"factor": 0}},
    {"recipe": "scale-body", "parameters": {"factor": -2}},
    {"recipe": "scale-body", "parameters": {"factor": True}},
    {"recipe": "scale-body", "parameters": {"factor": float("nan")}},
    {"recipe": "scale-body", "parameters": {"factor": float("inf")}},
    {"recipe": "scale-body", "parameters": {"scale_x": 2}},
    {"recipe": "scale-body", "parameters": {"uniform": False}},
    {"recipe": "scale-body", "parameters": {"about": "centroid"}},
    {"recipe": "scale-body", "options": {"basis": "YZ"}},
    {"recipe": "scale-body", "options": {"direction": -1}},
    {"recipe": "scale-body", "options": {"variant": "nonuniform-2-1-1"}},
    {"recipe": "scale-body", "options": {"variant": "about-centroid"}},
    {"recipe": "scale-body", "options": {"variant": "coordinate-system"}},
)
