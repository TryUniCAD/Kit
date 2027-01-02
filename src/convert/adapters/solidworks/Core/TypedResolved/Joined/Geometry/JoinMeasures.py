from math import isfinite as IsFinite

from interchange.brep.Topology.BrepModel import BrepModel
from interchange.geometry.Models.BoundingBox import BoundingBox
from interchange.geometry.Models.VectorPlane import PlaneVector
from interchange.geometry.Models.VectorSpace import SpaceVector
from interchange.Records.RecordTopology import TopologyCounts


# the ledge and upper cap together cover one plate footprint while the two volumes have distinct centroids
def JoinMeasures(
    Model: BrepModel,
    Outer: tuple[PlaneVector, ...],
    Inner: tuple[PlaneVector, ...],
    Thickness: float,
    Depth: float,
) -> tuple[TopologyCounts, SpaceVector]:
    Width, Height = Outer[2].x - Outer[0].x, Outer[2].y - Outer[0].y
    RiseWidth, RiseHeight = Inner[2].x - Inner[0].x, Inner[2].y - Inner[0].y
    RiseDepth = Depth - Thickness
    Footprint = Width * Height
    RiseVolume = RiseWidth * RiseHeight * RiseDepth
    Volume = Footprint * Thickness + RiseVolume
    SurfaceArea = 2 * (
        Footprint + (Width + Height) * Thickness + (RiseWidth + RiseHeight) * RiseDepth
    )
    if not all(
        IsFinite(Value) and Value > 0 for Value in (Volume, RiseVolume, SurfaceArea)
    ):
        raise ValueError("joined solid measures exceed the numeric range")
    Weight = RiseVolume / Volume
    BaseX, BaseY = Outer[0].x + Width / 2, Outer[0].y + Height / 2
    Centroid = SpaceVector(
        BaseX + Weight * (Inner[0].x + RiseWidth / 2 - BaseX),
        BaseY + Weight * (Inner[0].y + RiseHeight / 2 - BaseY),
        Thickness / 2 + Weight * (Depth / 2),
    )
    Bounds = BoundingBox(
        SpaceVector(Outer[0].x, Outer[0].y, 0.0),
        SpaceVector(Outer[2].x, Outer[2].y, Depth),
    )
    Summary = TopologyCounts(
        len(Model.bodies),
        len(Model.shells),
        len(Model.faces),
        len(Model.edges),
        len(Model.vertices),
        Volume,
        SurfaceArea,
        Bounds,
        True,
    )
    return Summary, Centroid
