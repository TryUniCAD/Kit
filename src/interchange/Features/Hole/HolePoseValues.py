from math import isclose as IsClose, isfinite as IsFinite

from interchange.Features.Hole.FeatureBoundHole import BoundHole
from interchange.Features.PlaneExtFrame import GetExtFrame
from interchange.geometry.Models.Selection import Selection
from interchange.geometry.Models.Transform import Transform
from interchange.geometry.Models.VectorPlane import PlaneVector
from interchange.geometry.Models.VectorSpace import SpaceVector


# a nonassociative hole point still needs its exact selected support frame while physical drilling must oppose the guarded outward support normal
def GetHolePose(
    Definition: BoundHole, Support: Selection, Position: Selection
) -> tuple[SpaceVector, SpaceVector]:
    FrameValue = Support.query.get("frame")
    Offset = Position.query.get("support_uv_mm")
    PointValue = Position.point
    if (
        not isinstance(FrameValue, Transform)
        or not isinstance(Offset, PlaneVector)
        or PointValue is None
    ):
        raise ValueError(
            "bound hole requires a typed support frame and selected point coordinates"
        )
    _ = GetExtFrame(FrameValue)
    if not all(
        IsFinite(Value)
        for Value in (Offset.x, Offset.y, PointValue.x, PointValue.y, PointValue.z)
    ):
        raise ValueError("bound hole point or support coordinates are nonfinite")
    Expected = (
        FrameValue.origin.x
        + FrameValue.x_axis.x * Offset.x
        + FrameValue.y_axis.x * Offset.y,
        FrameValue.origin.y
        + FrameValue.x_axis.y * Offset.x
        + FrameValue.y_axis.y * Offset.y,
        FrameValue.origin.z
        + FrameValue.x_axis.z * Offset.x
        + FrameValue.y_axis.z * Offset.y,
    )
    if not all(
        IsClose(Actual, Wanted, rel_tol=0.0, abs_tol=1e-8)
        for Actual, Wanted in zip(
            (PointValue.x, PointValue.y, PointValue.z), Expected, strict=True
        )
    ):
        raise ValueError(
            "bound hole point does not lie at its selected support frame coordinates"
        )
    Direction = Definition.Direction
    if not all(
        IsFinite(Value) for Value in (Direction.x, Direction.y, Direction.z)
    ) or not all(
        IsClose(Actual, -Wanted, rel_tol=0.0, abs_tol=1e-12)
        for Actual, Wanted in zip(
            (Direction.x, Direction.y, Direction.z),
            (FrameValue.z_axis.x, FrameValue.z_axis.y, FrameValue.z_axis.z),
            strict=True,
        )
    ):
        raise ValueError(
            "bound hole physical drilling does not oppose its selected support normal"
        )
    return PointValue, Direction
