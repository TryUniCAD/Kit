from math import isclose as IsClose
from typing import cast as CastValue

from interchange.document.Models.DocumentModel import CadDocument
from interchange.geometry.Models.GeometryCurves import CircleGeometry
from interchange.geometry.Models.Transform import Transform
from interchange.geometry.Models.VectorSpace import SpaceVector


# checking the observed world center distinguishes a correct sketch transform from a plausible rotated solid
def CheckFrameProfile(Document: CadDocument, Profile: dict[str, object]) -> None:
    Grid = CastValue(list[float], Profile["transform"])
    FrameValue = Transform(
        origin=SpaceVector(Grid[3] * 10, Grid[7] * 10, Grid[11] * 10),
        x_axis=SpaceVector(Grid[0], Grid[4], Grid[8]),
        y_axis=SpaceVector(Grid[1], Grid[5], Grid[9]),
        z_axis=SpaceVector(Grid[2], Grid[6], Grid[10]),
    )
    assert Document.support_planes[0].transform == FrameValue
    (Circle,) = (
        Entity.geometry
        for Entity in Document.sketches[0].entities
        if isinstance(Entity.geometry, CircleGeometry)
    )
    Center = CastValue(list[float], Profile["center_world_cm"])
    for Axis, Expected in zip(("x", "y", "z"), Center, strict=True):
        Actual = (
            getattr(FrameValue.origin, Axis)
            + getattr(FrameValue.x_axis, Axis) * Circle.center.x
            + getattr(FrameValue.y_axis, Axis) * Circle.center.y
        )
        assert IsClose(Actual, Expected * 10, abs_tol=1e-8)
