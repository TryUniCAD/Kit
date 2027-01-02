from math import isclose as IsClose, isfinite as IsFinite

from convert.Geometry.Extrude.Polygon.PolygonExtrude import BuildPrism
from convert.adapters.solidworks.Archive.Construction.Shells.OpenShellPlan import (
    OpenShellPlan,
)
from convert.adapters.solidworks.Core.Partition.PartMass import ReadPartMass
from convert.adapters.solidworks.Core.TypedResolved.Geometry.BuildBlock import (
    CloseBlock,
)
from convert.adapters.solidworks.Core.TypedResolved.Geometry.Stocks.BuildPocketShell import (
    MakePocketShell,
)
from interchange.brep.Topology.BrepModel import BrepModel
from interchange.geometry.Models.BoundingBox import BoundingBox
from interchange.geometry.Models.Transform import KTransformIdentity
from interchange.geometry.Models.VectorSpace import SpaceVector
from interchange.Records.RecordTopology import TopologyCounts


# a cavity stops at the wall thickness above the base and opens through only the upper cap
def ShellCavity(BodyId: str, Bounds: BoundingBox, WallMm: float) -> BrepModel:
    Lower, Upper = Bounds.minimum, Bounds.maximum
    First, LastX = Lower.x + WallMm, Upper.x - WallMm
    Bottom, LastY = Lower.y + WallMm, Upper.y - WallMm
    if not (Lower.x < First < LastX < Upper.x and Lower.y < Bottom < LastY < Upper.y):
        raise ValueError("Open shell has no representable inner rectangle")
    Lines = CloseBlock(
        ((First, Bottom), (LastX, Bottom), (LastX, LastY), (First, LastY))
    )
    return BuildPrism(f"{BodyId}-cavity", KTransformIdentity, Lines, WallMm, Upper.z)[0]


# separating the floor and walls avoids subtracting two nearly equal stock volumes for a thin shell
def ShellMeasures(
    Bounds: BoundingBox, WallMm: float
) -> tuple[float, float, SpaceVector]:
    Lower, Upper = Bounds.minimum, Bounds.maximum
    Width, Height, Depth = Upper.x - Lower.x, Upper.y - Lower.y, Upper.z
    Floor = Width * Height
    Sides = 2.0 * WallMm * (Width + Height - 2.0 * WallMm) * (Depth - WallMm)
    Volume = Floor * WallMm + Sides
    AreaValue = 2.0 * (
        Floor
        + (Width + Height) * Depth
        + (Width + Height - 4.0 * WallMm) * (Depth - WallMm)
    )
    if not (IsFinite(AreaValue) and IsFinite(Volume) and Volume > 0.0):
        raise ValueError("Open shell measures exceed the supported range")
    Center = SpaceVector(
        Lower.x + Width / 2.0,
        Lower.y + Height / 2.0,
        (WallMm + Depth * (Sides / Volume)) / 2.0,
    )
    return Volume, AreaValue, Center


# the signed shell moments must agree with the floor and walls of the regenerated selected stock
def ShellSolid(
    PlanValue: OpenShellPlan, BodyId: str
) -> tuple[BrepModel, TopologyCounts, SpaceVector]:
    Stock = PlanValue.StockValue
    if Stock.IsReversed or Stock.BodyId != BodyId:
        raise ValueError("Open shell disagrees with its selected stock")
    Lines = CloseBlock(
        tuple(
            (PointX * 1000.0, PointY * 1000.0) for PointX, PointY in Stock.VerticesValue
        )
    )
    Outer, _, _, Bounds = BuildPrism(
        BodyId, KTransformIdentity, Lines, 0.0, Stock.DepthValue * 1000.0
    )
    WallMm = PlanValue.ThicknessM * 1000.0
    Inner = ShellCavity(BodyId, Bounds, WallMm)
    Model = MakePocketShell(Outer, Inner, BodyId, f"{BodyId}-shell", UpperOnly=True)
    Volume, AreaValue, Center = ShellMeasures(Bounds, WallMm)
    Proof = ReadPartMass(Model, Bounds)
    if (
        Proof is None
        or not IsClose(Proof.Volume, Volume, rel_tol=1e-10)
        or not all(
            IsClose(Actual, Expected, rel_tol=1e-10, abs_tol=1e-9)
            for Actual, Expected in zip(
                Proof.Centroid, (Center.x, Center.y, Center.z), strict=True
            )
        )
    ):
        raise ValueError("Open shell boundary disagrees with the section measures")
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
    return Model, Summary, Center
