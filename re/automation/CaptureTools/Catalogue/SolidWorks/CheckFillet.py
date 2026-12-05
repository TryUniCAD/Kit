# SPDX-License-Identifier: LicenseRef-PolyForm-Strict-1.0.0
# SPDX-FileCopyrightText: Copyright (c) 2026 Odin Glynn-Martin, Stephen Harcourt, James Harcourt
#
# This SPDX license identifier and copyright notice must not be
# removed, altered, or obscured. Doing so is a material breach of
# the PolyForm Strict License 1.0.0 and voids all licenses granted
# to you under it immediately and permanently.

from math import isclose

from CaptureTools.Catalogue.SolidWorks.CheckProfile import IsSamePoint


# exact native fillet identity and semantic edge ownership remain distinct from matching final volume
def CheckFillet(Program, Feature):
    Operation, Seed = Program["operation"], Program["seed"]
    Reading = Feature["operation"]
    if not isinstance(Reading, dict) or Feature["type"] != "Fillet" or "SeedFeature" not in Feature["parents"]:
        raise ValueError("SOLIDWORKS fillet lost its typed feature or seed dependency")
    Expected = {
        "kind": "fillet",
        "type": 0,
        "profile_type": 0,
        "overflow_type": 0,
        "asymmetric": False,
        "curvature_continuous": False,
        "multiple_radius": False,
        "constant_width": False,
        "tangent_propagation": Operation["tangent_propagation"],
    }
    if any(Reading[Name] != Value for Name, Value in Expected.items()) or not isclose(
        Reading["radius_m"], Operation["radius_mm"] / 1000, rel_tol=1e-9, abs_tol=1e-9
    ):
        raise ValueError("SOLIDWORKS native constant-radius fillet definition differs")
    Edges = Reading["selected_edges_mm"]
    First = [Seed["width_mm"], Seed["depth_mm"], 0.0]
    Last = [Seed["width_mm"], Seed["depth_mm"], Seed["height_mm"]]
    if len(Edges) != 1 or Edges[0] is None or len(Edges[0]) != 2 or not (
        (IsSamePoint(Edges[0][0], First) and IsSamePoint(Edges[0][1], Last))
        or (IsSamePoint(Edges[0][1], First) and IsSamePoint(Edges[0][0], Last))
    ):
        raise ValueError("SOLIDWORKS fillet selected edge does not match the unique semantic corner")
