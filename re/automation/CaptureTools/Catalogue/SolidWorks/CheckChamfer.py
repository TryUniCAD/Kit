# SPDX-License-Identifier: LicenseRef-PolyForm-Strict-1.0.0
# SPDX-FileCopyrightText: Copyright (c) 2026 Odin Glynn-Martin, Stephen Harcourt, James Harcourt
#
# This SPDX license identifier and copyright notice must not be
# removed, altered, or obscured. Doing so is a material breach of
# the PolyForm Strict License 1.0.0 and voids all licenses granted
# to you under it immediately and permanently.

from math import isclose, pi

from CaptureTools.Catalogue.SolidWorks.CheckProfile import IsSamePoint


# actual angle-distance identity and the selected semantic edge must agree independently of final solid volume
def CheckChamfer(Program, Feature):
    Operation, Seed = Program["operation"], Program["seed"]
    Reading = Feature["operation"]
    if not isinstance(Reading, dict) or Feature["type"] != "Chamfer" or "SeedFeature" not in Feature["parents"]:
        raise ValueError("SOLIDWORKS chamfer lost its typed feature or seed dependency")
    Expected = {
        "kind": "chamfer",
        "type": 1,
        "flipped": False,
        "keep_features": False,
        "tangent_propagation": False,
    }
    if any(Reading[Name] != Value for Name, Value in Expected.items()) or not isclose(
        Reading["distance1_m"], Operation["distance_mm"] / 1000, rel_tol=1e-9, abs_tol=1e-9
    ) or not isclose(Reading["angle_rad"], pi / 4, rel_tol=1e-9, abs_tol=1e-9):
        raise ValueError("SOLIDWORKS native angle-distance chamfer definition differs")
    Edges = Reading["selected_edges_mm"]
    First = [Seed["width_mm"], Seed["depth_mm"], 0.0]
    Last = [Seed["width_mm"], Seed["depth_mm"], Seed["height_mm"]]
    if len(Edges) != 1 or Edges[0] is None or len(Edges[0]) != 2 or not (
        (IsSamePoint(Edges[0][0], First) and IsSamePoint(Edges[0][1], Last))
        or (IsSamePoint(Edges[0][1], First) and IsSamePoint(Edges[0][0], Last))
    ):
        raise ValueError("SOLIDWORKS chamfer selected edge differs from the unique semantic corner")
