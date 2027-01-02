from math import isclose as IsClose, isfinite as IsFinite, pi as PiValue
from typing import TypeAlias

from convert.Geometry.Extrude.Circular.CircularExtrude import BuildCircular
from convert.Geometry.Extrude.Polygon.PolygonExtrude import BuildPrism
from convert.Geometry.Extrude.Trimmed.TrimPrism import BuildTrimPrism
from convert.Geometry.Revolve.SweepVector import OffsetVector
from convert.adapters.solidworks.Archive.Construction.Circles.CircleInput import (
    CircleInput,
)
from convert.adapters.solidworks.Archive.Construction.System.PrincipalFrame import (
    PrincipalFrame,
)
from convert.adapters.solidworks.Archive.Construction.ThroughAll.ThroughStock import (
    ThroughStock,
)
from convert.adapters.solidworks.Core.TypedResolved.Geometry.BuildBlock import (
    CloseBlock,
)
from convert.adapters.solidworks.Core.TypedResolved.Geometry.Stocks.BuildNotchRing import (
    BuildNotchRing,
)
from convert.adapters.solidworks.Core.TypedResolved.Geometry.Stocks.BuildPocketShell import (
    MakePocketShell,
)
from interchange.brep.Topology.BrepModel import BrepModel
from interchange.geometry.Models.BoundingBox import BoundingBox
from interchange.geometry.Models.GeometryCurves import CircleGeometry, LineGeometry
from interchange.geometry.Models.Transform import Transform
from interchange.geometry.Models.VectorPlane import PlaneVector
from interchange.geometry.Models.VectorSpace import SpaceVector

# each bounded prism contributes its own area volume and world extents to the corresponding stock
KStockShape: TypeAlias = tuple[BrepModel, float, float, BoundingBox]


# a fully enclosed through hole adds two inner cap loops and replaces the removed discs with an inward wall
def BoreStock(
    BodyId: str,
    Stock: KStockShape,
    Frame: Transform,
    Circle: CircleGeometry,
    Depth: float,
) -> KStockShape:
    Original, Volume, AreaValue, Bounds = Stock
    Radius = Circle.radius
    Cylinder, Removed, _, _ = BuildCircular(
        f"{BodyId}-tool", Frame, Circle, 0.0, Depth, Radius, Radius
    )
    Model = MakePocketShell(Original, Cylinder, BodyId, f"{BodyId}-through")
    return (
        Model,
        Volume - Removed,
        AreaValue + 2.0 * PiValue * Radius * (Depth - Radius),
        Bounds,
    )


# the material removed from a side notch has its own centroid even when the circle centre falls outside the stock
def CutSection(
    BodyId: str,
    Stock: KStockShape,
    Frame: Transform,
    Lines: tuple[LineGeometry, ...],
    Depth: float,
    Cutter: CircleInput,
    Middle: PlaneVector,
) -> tuple[KStockShape, PlaneVector]:
    Center = PlaneVector(*(Value * 1000.0 for Value in Cutter.CenterValue))
    Radius = Cutter.RadiusValue * 1000.0
    First, Upper = Lines[0].start, Lines[2].start
    if (
        First.x < Center.x - Radius < Center.x + Radius < Upper.x
        and First.y < Center.y - Radius < Center.y + Radius < Upper.y
    ):
        Shape = BoreStock(BodyId, Stock, Frame, CircleGeometry(Center, Radius), Depth)
        LossValue, Removed = PiValue * Radius**2, Center
    else:
        Boundary, LossValue, Removed = BuildNotchRing(Lines, Center, Radius)
        Shape = BuildTrimPrism(BodyId, Frame, Boundary, 0.0, Depth)
    Remaining = Stock[1] / Depth - LossValue
    if Remaining <= 0.0 or not IsClose(Shape[1], Remaining * Depth, rel_tol=1e-10):
        raise ValueError("Selected stock volume disagrees with the removed section")
    Ratio = LossValue / Remaining
    return Shape, PlaneVector(
        Middle.x + Ratio * (Middle.x - Removed.x),
        Middle.y + Ratio * (Middle.y - Removed.y),
    )


# support axes and forward depth determine the uncut body as well as the frame for the selected section
def StockShape(
    Stock: ThroughStock, BodyId: str, Cutter: CircleInput | None
) -> tuple[KStockShape, SpaceVector]:
    AxesValue = PrincipalFrame(Stock.AxisValue)
    Frame = Transform(
        SpaceVector(*AxesValue.OriginValue),
        SpaceVector(*AxesValue.AxisU),
        SpaceVector(*AxesValue.AxisV),
        SpaceVector(*AxesValue.NormalValue),
    )
    Lines = CloseBlock(
        tuple(
            (Across * 1000.0, Upward * 1000.0) for Across, Upward in Stock.VerticesValue
        )
    )
    First, Upper = Lines[0].start, Lines[2].start
    Middle = PlaneVector((First.x + Upper.x) / 2.0, (First.y + Upper.y) / 2.0)
    Depth = Stock.DepthValue * 1000.0
    Shape = BuildPrism(BodyId, Frame, Lines, 0.0, Depth)
    if Cutter is not None:
        Shape, Middle = CutSection(BodyId, Shape, Frame, Lines, Depth, Cutter, Middle)
    Point = OffsetVector(Frame.origin, Frame.x_axis, Middle.x)
    Point = OffsetVector(Point, Frame.y_axis, Middle.y)
    Point = OffsetVector(Point, Frame.z_axis, Depth / 2.0)
    if not all(
        IsFinite(Value) for Value in (Shape[1], Shape[2], Point.x, Point.y, Point.z)
    ):
        raise ValueError("Generated stock measures exceed the supported range")
    return Shape, Point
