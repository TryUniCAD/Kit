# SPDX-License-Identifier: LicenseRef-PolyForm-Strict-1.0.0
# SPDX-FileCopyrightText: Copyright (c) 2026 Odin Glynn-Martin, Stephen Harcourt, James Harcourt
#
# This SPDX license identifier and copyright notice must not be
# removed, altered, or obscured. Doing so is a material breach of
# the PolyForm Strict License 1.0.0 and voids all licenses granted
# to you under it immediately and permanently.

from math import isclose


def ChamferLegs(Body, Core):
    Faces = []
    for Index in range(Body.faces.count):
        Face = Body.faces.item(Index)
        Geometry = Core.Plane.cast(Face.geometry)
        if (
            Geometry is not None
            and abs(Geometry.normal.z) < 1e-8
            and abs(Geometry.normal.x) > 1e-8
            and abs(Geometry.normal.y) > 1e-8
        ):
            Box = Face.boundingBox
            Faces.append([40 - Box.minPoint.x * 10, 20 - Box.minPoint.y * 10])
    if len(Faces) != 1:
        raise RuntimeError("fusion did not create one vertical planar chamfer face")
    return Faces[0]


def ChamferRecipe(Calls, Root, Seed):
    Body = Root.bRepBodies.item(0)
    Edges = []
    for Index in range(Body.edges.count):
        Edge = Body.edges.item(Index)
        Points = [Edge.startVertex.geometry, Edge.endVertex.geometry]
        if all(
            isclose(Point.x, 4, abs_tol=1e-8) and isclose(Point.y, 2, abs_tol=1e-8)
            for Point in Points
        ) and isclose(abs(Points[1].z - Points[0].z), 1, abs_tol=1e-8):
            Edges.append(Edge)
    if len(Edges) != 1:
        raise RuntimeError("fusion seed has no unique requested vertical chamfer edge")
    Features = Root.features.chamferFeatures
    Input = Calls.Call("ChamferFeatures.createInput2", Features.createInput2)
    Calls.Call(
        "ChamferEdgeSets.addTwoDistancesChamferEdgeSet",
        Input.chamferEdgeSets.addTwoDistancesChamferEdgeSet,
        Calls.Collection(Edges[0]),
        Calls.Value("distance_x_mm"),
        Calls.Value("distance_y_mm"),
        False,
        False,
    )
    Feature = Calls.Call("ChamferFeatures.add", Features.add, Input)
    Design = Root.parentDesign
    Expected = [
        Design.allParameters.itemByName(Name).value * 10
        for Name in ("distance_x_mm", "distance_y_mm")
    ]
    Legs = ChamferLegs(Root.bRepBodies.item(0), Calls.Core)
    if not all(
        isclose(Value, Target, rel_tol=1e-9, abs_tol=1e-6)
        for Value, Target in zip(Legs, Expected, strict=True)
    ):
        if not all(
            isclose(Value, Target, rel_tol=1e-9, abs_tol=1e-6)
            for Value, Target in zip(Legs, reversed(Expected), strict=True)
        ):
            raise RuntimeError(
                "fusion chamfer dimensions do not match either edge orientation"
            )
        Calls.Call("TimelineObject.rollTo", Feature.timelineObject.rollTo, True)
        try:
            Calls.Set(
                Calls.Fusion.TwoDistancesChamferEdgeSet.cast(Feature.edgeSets.item(0)),
                "isFlipped",
                True,
            )
        finally:
            Design.timeline.moveToEnd()
        if Design.computeAll() is not True or not all(
            isclose(Value, Target, rel_tol=1e-9, abs_tol=1e-6)
            for Value, Target in zip(
                ChamferLegs(Root.bRepBodies.item(0), Calls.Core), Expected, strict=True
            )
        ):
            raise RuntimeError(
                "fusion refused the requested world oriented chamfer legs"
            )
    return Feature
