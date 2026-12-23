# SPDX-License-Identifier: LicenseRef-PolyForm-Strict-1.0.0
# SPDX-FileCopyrightText: Copyright (c) 2026 Odin Glynn-Martin, Stephen Harcourt, James Harcourt
#
# This SPDX license identifier and copyright notice must not be
# removed, altered, or obscured. Doing so is a material breach of
# the PolyForm Strict License 1.0.0 and voids all licenses granted
# to you under it immediately and permanently.

from itertools import product
from math import isclose, isfinite


# source identity comes from the actual rolled-back seed faces and body geometry rather than an empty selection array

def CheckScaleSource(Program, Source):
    if not isinstance(Source, dict) or type(Source["body_count"]) is not int or Source["body_count"] != 1 or Source["body_name"] != "SeedBody" or type(Source["surface_body_count"]) is not int or Source["surface_body_count"] != 0:
        raise ValueError("SOLIDWORKS scale rollback source body differs")
    Seed = Program["seed"]
    Bounds = [0.0, 0.0, 0.0] + [Seed[Key] for Key in ("width_mm", "depth_mm", "height_mm")]
    Actual = Source["bounds_mm"]
    if len(Actual) != 6 or any(type(Value) not in (int, float) or not isfinite(Value) or not isclose(Value, Target, rel_tol=1e-9, abs_tol=1e-6) for Value, Target in zip(Actual, Bounds, strict=True)):
        raise ValueError("SOLIDWORKS scale rollback source bounds differ")
    Vertices = Source["vertices_mm"]
    Corners = list(product(*[(0, Value) for Value in Bounds[3:]]))
    if len(Vertices) != 8 or any(sum(len(Point) == 3 and all(type(Value) in (int, float) and isfinite(Value) and isclose(Value, Target, rel_tol=1e-9, abs_tol=1e-6) for Value, Target in zip(Point, Corner, strict=True)) for Point in Vertices) != 1 for Corner in Corners):
        raise ValueError("SOLIDWORKS scale rollback source vertices differ")
    if type(Source["face_count"]) is not int or Source["face_count"] != 6 or type(Source["seed_face_count"]) is not int or Source["seed_face_count"] != 6 or Source["face_planar"] != [True] * 6 or any(type(Value) is not bool for Value in Source["face_planar"]) or Source["face_owner_names"] != ["SeedFeature"] * 6:
        raise ValueError("SOLIDWORKS scale rollback source faces differ")
    for Field in ("face_owner_equalities", "seed_face_body_equalities", "face_seed_matches"):
        Values = Source[Field]
        if len(Values) != 6 or any(type(Value) is not int or Value != 1 for Value in Values):
            raise ValueError("SOLIDWORKS scale rollback source identity differs")
