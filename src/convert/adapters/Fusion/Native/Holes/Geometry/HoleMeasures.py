from math import pi as PiValue

from convert.adapters.Fusion.Native.Holes.Geometry.HoleShape import HoleShape
from interchange.geometry.Models.BoundingBox import BoundingBox
from interchange.geometry.Models.VectorSpace import SpaceVector


# independent subtraction of the authored cylindrical tool determines volume area and centroid without using vendor caches
def HoleMeasures(Shape: HoleShape) -> tuple[float, float, SpaceVector, BoundingBox]:
    StockVolume = Shape.Width * Shape.Depth * Shape.Height
    ToolVolume = PiValue * Shape.Radius**2 * Shape.HoleDepth
    Volume = StockVolume - ToolVolume
    StockCenter = (
        Shape.Origin.x + Shape.Width / 2,
        Shape.Origin.y + Shape.Depth / 2,
        Shape.Origin.z + Shape.Height / 2,
    )
    ToolCenter = (
        Shape.Position.x,
        Shape.Position.y,
        Shape.Position.z - Shape.HoleDepth / 2,
    )
    Center = SpaceVector(
        *(
            (StockVolume * First - ToolVolume * Second) / Volume
            for First, Second in zip(StockCenter, ToolCenter, strict=True)
        )
    )
    AreaValue = (
        2
        * (
            Shape.Width * Shape.Depth
            + Shape.Width * Shape.Height
            + Shape.Depth * Shape.Height
        )
        + 2 * PiValue * Shape.Radius * Shape.HoleDepth
    )
    BoundsValue = BoundingBox(
        Shape.Origin,
        SpaceVector(
            Shape.Origin.x + Shape.Width,
            Shape.Origin.y + Shape.Depth,
            Shape.Origin.z + Shape.Height,
        ),
    )
    return Volume, AreaValue, Center, BoundsValue
