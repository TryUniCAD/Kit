# SPDX-License-Identifier: LicenseRef-PolyForm-Strict-1.0.0
# SPDX-FileCopyrightText: Copyright (c) 2026 Odin Glynn-Martin, Stephen Harcourt, James Harcourt
#
# This SPDX license identifier and copyright notice must not be
# removed, altered, or obscured. Doing so is a material breach of
# the PolyForm Strict License 1.0.0 and voids all licenses granted
# to you under it immediately and permanently.


from itertools import product
from math import isclose, isfinite, radians


# exact original face corners and native ownership prevent a different neutral plane from hiding behind equivalent moments
def CheckDraftFace(Face, Axis, Position):
    if not isinstance(Face, dict) or Face["body_name"] != "SeedBody" or Face["owner_name"] != "SeedFeature" or type(Face["owner_equality"]) is not int or Face["owner_equality"] != 1:
        raise ValueError("SOLIDWORKS draft source face ownership differs")
    Corners = [Point for Point in product((0, 40), (0, 20), (0, 10)) if Point[Axis] == Position]
    Points = Face["points_mm"]
    Same = lambda A, B: len(A) == len(B) == 3 and all(type(X) in (int, float) and isfinite(X) and isclose(X, Y, rel_tol=1e-9, abs_tol=1e-6) for X, Y in zip(A, B, strict=True))
    if len(Points) < 4 or any(not any(Same(Point, Corner) for Corner in Corners) for Point in Points) or any(not any(Same(Point, Corner) for Point in Points) for Corner in Corners):
        raise ValueError("SOLIDWORKS draft source face corners differ")
    Normal = [0.0, 0.0, 0.0];Normal[Axis] = -1.0 if Position == 0 else 1.0
    if len(Face["normal"]) != 3 or any(type(A) not in (int, float) or not isfinite(A) or not isclose(A, B, rel_tol=1e-9, abs_tol=1e-9) for A, B in zip(Face["normal"], Normal, strict=True)):
        raise ValueError("SOLIDWORKS draft source face normal differs")


# only the bounded neutral plane draft may claim the authored angle and four side references
def CheckDraft(Program, Feature):
    Reading = Feature["operation"]
    if Feature["type"] != "Draft" or "SeedFeature" not in Feature["parents"] or not isinstance(Reading, dict) or Reading["kind"] != "draft_neutral":
        raise ValueError("SOLIDWORKS draft lost its typed seed dependency")
    if type(Reading["draft_type"]) is not int or Reading["draft_type"] != 0 or Reading["reverse_direction"] is not True or Reading["allow_reduced_angle"] is not False or type(Reading["face_propagation"]) is not int or Reading["face_propagation"] != 0:
        raise ValueError("SOLIDWORKS neutral draft type or options differ")
    if not isclose(Reading["angle_rad"], radians(Program["operation"]["angle_deg"]), rel_tol=1e-9, abs_tol=1e-9):
        raise ValueError("SOLIDWORKS native draft angle differs")
    if type(Reading["faces_to_draft_count"]) is not int or Reading["faces_to_draft_count"] != 4 or len(Reading["draft_faces"]) != 4 or type(Reading["parting_line_count"]) is not int or Reading["parting_line_count"] != Reading["faces_to_draft_count"]:
        raise ValueError("SOLIDWORKS neutral draft face roster differs")
    CheckDraftFace(Reading["neutral_face"], 2, 0)
    for Axis, Position in [(0, 0), (0, 40), (1, 0), (1, 20)]:
        Matching = [Face for Face in Reading["draft_faces"] if all(len(Point) == 3 and isclose(Point[Axis], Position, rel_tol=1e-9, abs_tol=1e-6) for Point in Face["points_mm"])]
        if len(Matching) != 1:
            raise ValueError("SOLIDWORKS draft side references are missing or ambiguous")
        CheckDraftFace(Matching[0], Axis, Position)
