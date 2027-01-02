from math import isfinite as IsFinite, tau as FullTurn

from convert.Geometry.Extrude.Circular.CircularExtrude import BuildCircular
from convert.Geometry.Extrude.Polygon.PolygonExtrude import BuildPrism
from convert.Geometry.Extrude.Polygon.PrismFrame import PlacePrismPoint
from convert.adapters.solidworks.Core.TypedResolved.Geometry.BuildBlock import (
    CloseBlock,
)
from convert.adapters.solidworks.Core.TypedResolved.Geometry.Stocks.BuildPocketShell import (
    MakePocketShell,
)
from interchange.brep.Topology.BrepMath import IsFiniteSpace
from interchange.brep.Topology.BrepModel import BrepModel
from interchange.geometry.Models.GeometryCurves import CircleGeometry
from interchange.geometry.Models.Transform import Transform
from interchange.geometry.Models.VectorPlane import PlaneVector
from interchange.geometry.Models.VectorSpace import SpaceVector
from interchange.Records.RecordTopology import TopologyCounts


# the pocket floor replaces the missing entrance disc while the cavity shifts mass away from the cutter
def PocketBody(
    BodyId: str,
    Frame: Transform,
    Points: tuple[tuple[float, float], ...],
    Depth: float,
    Center: tuple[float, float],
    Radius: float,
    CutDepth: float,
) -> tuple[BrepModel, TopologyCounts, SpaceVector]:
    if not BodyId.strip() or len(Points) != 4 or not 0.0 < CutDepth < Depth:
        raise ValueError("A blind pocket requires a rectangular body with a floor")
    XValues, YValues = zip(*Points, strict=True)
    CenterX, CenterY = Center
    if (
        len(set(XValues)) != 2
        or len(set(YValues)) != 2
        or not min(XValues) < CenterX - Radius < CenterX + Radius < max(XValues)
        or not min(YValues) < CenterY - Radius < CenterY + Radius < max(YValues)
    ):
        raise ValueError("The pocket must be strictly inside the rectangular stock")
    Stock, Original, AreaValue, Bounds = BuildPrism(
        BodyId, Frame, CloseBlock(Points), 0.0, Depth
    )
    Circle = CircleGeometry(PlaneVector(CenterX, CenterY), Radius)
    ToolValue, Removed, _, _ = BuildCircular(
        f"{BodyId}-tool", Frame, Circle, 0.0, CutDepth, Radius, Radius
    )
    Volume = Original - Removed
    AreaValue += FullTurn * Radius * CutDepth
    if Volume <= 0.0 or not IsFinite(AreaValue):
        raise ValueError("Pocket measures exceed the supported range")
    Ratio = Removed / Volume
    MiddleX = min(XValues) / 2.0 + max(XValues) / 2.0
    MiddleY = min(YValues) / 2.0 + max(YValues) / 2.0
    Middle = PlaneVector(
        MiddleX + Ratio * (MiddleX - CenterX),
        MiddleY + Ratio * (MiddleY - CenterY),
    )
    Height = Depth / 2.0 + Ratio * ((Depth - CutDepth) / 2.0)
    Centroid = PlacePrismPoint(Frame, Middle, Height)
    if not IsFiniteSpace(Centroid):
        raise ValueError("Pocket centroid exceeds the supported range")
    Model = MakePocketShell(
        Stock, ToolValue, BodyId, f"{BodyId}-pocket", LowerOnly=True
    )
    Summary = TopologyCounts(
        solid_count=len(Model.bodies),
        shell_count=len(Model.shells),
        face_count=len(Model.faces),
        edge_count=len(Model.edges),
        vertex_count=len(Model.vertices),
        volume=Volume,
        surface_area=AreaValue,
        bounding_box=Bounds,
        valid=True,
    )
    return Model, Summary, Centroid
