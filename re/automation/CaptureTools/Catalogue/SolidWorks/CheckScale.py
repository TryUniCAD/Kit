# SPDX-License-Identifier: LicenseRef-PolyForm-Strict-1.0.0
# SPDX-FileCopyrightText: Copyright (c) 2026 Odin Glynn-Martin, Stephen Harcourt, James Harcourt
#
# This SPDX license identifier and copyright notice must not be
# removed, altered, or obscured. Doing so is a material breach of
# the PolyForm Strict License 1.0.0 and voids all licenses granted
# to you under it immediately and permanently.

from math import isclose

from CaptureTools.Catalogue.SolidWorks.CheckScaleSource import CheckScaleSource


# matching geometry alone cannot certify uniform origin scaling or its retained source body

def CheckScale(Program, Feature):
    Reading = Feature["operation"]
    if not isinstance(Reading, dict) or Feature["type"] != "Scale" or "SeedFeature" not in Feature["parents"]:
        raise ValueError("SOLIDWORKS scale lost its typed feature or seed dependency")
    if Reading["kind"] != "scale_body" or type(Reading["scale_type"]) is not int or Reading["scale_type"] != 1 or Reading["uniform"] is not True:
        raise ValueError("SOLIDWORKS native scale is not uniform about the origin")
    if type(Reading["factor"]) not in (int, float) or not isclose(Reading["factor"], Program["operation"]["factor"], rel_tol=1e-9, abs_tol=1e-9):
        raise ValueError("SOLIDWORKS native uniform scale factor differs")
    if "source_body" not in Reading:
        raise ValueError("SOLIDWORKS scale lacks an independent rollback source witness")
    Source = Reading["source_body"]
    CheckScaleSource(Program, Source)
    Count = Reading["body_count"]
    if type(Count) is not int or Count not in (0, 1) or Reading["body_names"] != (["SeedBody"] if Count == 1 else []):
        raise ValueError("SOLIDWORKS scale source body roster differs")
    if Source["selected_body_equalities"] != [1] * Count or any(type(Value) is not int for Value in Source["selected_body_equalities"]):
        raise ValueError("SOLIDWORKS scale selected body differs from its measured source")
    if Reading["has_coordinate_system"] is not False:
        raise ValueError("SOLIDWORKS origin scale unexpectedly acquired a coordinate system")
