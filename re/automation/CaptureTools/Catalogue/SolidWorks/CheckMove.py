# SPDX-License-Identifier: LicenseRef-PolyForm-Strict-1.0.0
# SPDX-FileCopyrightText: Copyright (c) 2026 Odin Glynn-Martin, Stephen Harcourt, James Harcourt
#
# This SPDX license identifier and copyright notice must not be
# removed, altered, or obscured. Doing so is a material breach of
# the PolyForm Strict License 1.0.0 and voids all licenses granted
# to you under it immediately and permanently.

from math import isclose


# unchanged volume cannot certify placement or the retained editable movement owner

def CheckMove(Program, Feature):
    Reading = Feature["operation"]
    if not isinstance(Reading, dict) or Feature["type"] != "MoveCopyBody" or "SeedFeature" not in Feature["parents"]:
        raise ValueError("SOLIDWORKS move lost its typed feature or seed dependency")
    if Reading["kind"] != "move_body" or type(Reading["transform_type"]) is not int or Reading["transform_type"] != 1 or Reading["copy"] is not False:
        raise ValueError("SOLIDWORKS native movement is not translation without copying")
    Expected = [Program["operation"]["dx_mm"] / 1000, 0.0, 0.0]
    Actual = Reading["translation_m"]
    if len(Actual) != 3 or any(not isclose(Value, Target, rel_tol=1e-9, abs_tol=1e-9) for Value, Target in zip(Actual, Expected, strict=True)):
        raise ValueError("SOLIDWORKS native movement axes differ")
    if type(Reading["body_count"]) is not int or Reading["body_count"] != 1 or Reading["body_names"] != ["SeedBody"]:
        raise ValueError("SOLIDWORKS move source body roster differs")
    if Reading["has_transform_reference"] is not False or Reading["has_translation_vertex"] is not False:
        raise ValueError("SOLIDWORKS move unexpectedly acquired a reference dependency")
