# SPDX-License-Identifier: LicenseRef-PolyForm-Strict-1.0.0
# SPDX-FileCopyrightText: Copyright (c) 2026 Odin Glynn-Martin, Stephen Harcourt, James Harcourt
#
# This SPDX license identifier and copyright notice must not be
# removed, altered, or obscured. Doing so is a material breach of
# the PolyForm Strict License 1.0.0 and voids all licenses granted
# to you under it immediately and permanently.

from math import isclose

from CaptureTools.Catalogue.SolidWorks.CheckProfile import IsSamePoint


# matching volume cannot replace the typed inward definition and uniquely removed seed face

def CheckShell(Program, Feature):
    Reading = Feature["operation"]
    if not isinstance(Reading, dict) or Feature["type"] != "Shell" or "SeedFeature" not in Feature["parents"]:
        raise ValueError("SOLIDWORKS shell lost its typed feature or seed dependency")
    if Reading["kind"] != "shell" or type(Reading["direction"]) is not int or Reading["direction"] != 0 or not isclose(
        Reading["thickness_m"], Program["operation"]["thickness_mm"] / 1000, rel_tol=1e-9, abs_tol=1e-9
    ):
        raise ValueError("SOLIDWORKS native inward shell definition differs")
    if type(Reading["removed_face_count"]) is not int or Reading["removed_face_count"] != 1 or type(Reading["multiple_thickness_count"]) is not int or Reading["multiple_thickness_count"] != 0 or type(Reading["multiple_thickness_faces"]) is not int or Reading["multiple_thickness_faces"] != 0:
        raise ValueError("SOLIDWORKS shell removed or alternate-thickness face roster differs")
    Faces = Reading["removed_faces"]
    Seed = Program["seed"]
    Corners = [[First, Second, Seed["height_mm"]] for First in (0, Seed["width_mm"]) for Second in (0, Seed["depth_mm"])]
    if len(Faces) != 1 or Faces[0]["body_name"] != "SeedBody" or not IsSamePoint(Faces[0]["normal"], [0, 0, 1]):
        raise ValueError("SOLIDWORKS shell removed face body or orientation differs")
    Points = Faces[0]["points_mm"]
    if Points is None or len(Points) < 4 or any(not any(IsSamePoint(Point, Corner) for Corner in Corners) for Point in Points) or any(not any(IsSamePoint(Point, Corner) for Point in Points) for Corner in Corners):
        raise ValueError("SOLIDWORKS shell lacks its unique generated top face witness")
