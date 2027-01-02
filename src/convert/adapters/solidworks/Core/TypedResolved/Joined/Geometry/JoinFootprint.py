from convert.adapters.solidworks.Archive.Construction.ThroughAll.ThroughStock import (
    ThroughStock,
)
from interchange.brep.Topology.BrepMath import IsFinitePlane
from interchange.geometry.Models.VectorPlane import PlaneVector


# the common ledge needs both placed outlines to remain rectangular in the same millimetre frame
def JoinFootprint(Stock: ThroughStock) -> tuple[PlaneVector, ...]:
    Points = tuple(
        PlaneVector(Horizontal / 0.001, Vertical / 0.001)
        for Horizontal, Vertical in Stock.VerticesValue
    )
    Lower, Right, Upper, LeftEdge = Points
    if (
        Stock.AxisValue != "z"
        or not all(IsFinitePlane(Point) for Point in Points)
        or Right != PlaneVector(Upper.x, Lower.y)
        or LeftEdge != PlaneVector(Lower.x, Upper.y)
    ):
        raise ValueError("joined solid requires two canonical Front rectangles")
    return Points
