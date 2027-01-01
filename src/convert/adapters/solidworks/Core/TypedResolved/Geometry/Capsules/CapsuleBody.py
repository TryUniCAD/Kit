from math import dist as Distance, isfinite as IsFinite, pi as HalfTurn

from convert.Geometry.Extrude.Polygon.PrismFrame import CheckPrismFrame, PlacePrismPoint
from convert.Geometry.Extrude.Trimmed.TrimBounds import GetTrimBounds
from convert.Geometry.Extrude.Trimmed.TrimEdges import BuildTrimEdges
from convert.Geometry.Extrude.Trimmed.TrimFaces import BuildTrimFaces
from convert.Geometry.Extrude.Trimmed.TrimOperand import KTrimUse
from convert.Geometry.Extrude.Trimmed.TrimOrder import JoinTolerance
from convert.Geometry.Revolve.SweepModel import BuildSweepModel
from convert.adapters.solidworks.Core.TypedResolved.Geometry.Capsules.CapsuleRim import (
    CapsuleRim,
)
from interchange.brep.Topology.BrepModel import BrepModel
from interchange.geometry.Models.Transform import Transform
from interchange.geometry.Models.VectorPlane import PlaneVector
from interchange.geometry.Models.VectorSpace import SpaceVector
from interchange.Records.RecordTopology import TopologyCounts


# capsule symmetry fixes the centroid midway between arc centres at half depth
def CapsuleBody(
    BodyId: str,
    Frame: Transform,
    Points: tuple[tuple[float, float], ...],
    Depth: float,
    Radius: float,
    Start: float,
) -> tuple[BrepModel, TopologyCounts, SpaceVector]:
    if (
        not BodyId.strip()
        or len(set(Points)) != 6
        or not all(IsFinite(Value) for Point in Points for Value in Point)
        or not all(map(IsFinite, (Depth, Radius, Start)))
        or Depth <= 0.0
        or Radius <= 0.0
    ):
        raise ValueError(
            "Capsule requires a body, six distinct points and positive dimensions"
        )
    CheckPrismFrame(Frame)
    Operands = CapsuleRim(Points, Radius, Start)
    LeftCenter, RightCenter = Points[4:]
    Length = Distance(LeftCenter, RightCenter)
    CapArea = HalfTurn * Radius * Radius + 2.0 * Radius * Length
    Perimeter = 2.0 * (HalfTurn * Radius + Length)
    Volume = CapArea * Depth
    SurfaceArea = 2.0 * CapArea + Perimeter * Depth
    if not (
        IsFinite(Volume)
        and Volume > 0.0
        and IsFinite(SurfaceArea)
        and SurfaceArea > 0.0
    ):
        raise ValueError("Capsule measures exceed floating range")
    Prefix = f"{BodyId}-capsule"
    Joins = tuple(Portion.Start for Portion in Operands)
    RingUses: tuple[KTrimUse, ...] = tuple((Portion, False) for Portion in Operands)
    Vertices, Curves, Edges = BuildTrimEdges(
        Prefix, Frame, Joins, RingUses, 0.0, Depth, JoinTolerance(Operands)
    )
    Surfaces, Faces, Loops, Coedges = BuildTrimFaces(
        Prefix, Frame, Curves, Edges, RingUses, 0.0, Depth
    )
    Model = BuildSweepModel(
        BodyId, Prefix, Curves, Surfaces, Vertices, Edges, Faces, Loops, Coedges
    )
    Summary = TopologyCounts(
        solid_count=len(Model.bodies),
        shell_count=len(Model.shells),
        face_count=len(Model.faces),
        edge_count=len(Model.edges),
        vertex_count=len(Model.vertices),
        volume=Volume,
        surface_area=SurfaceArea,
        bounding_box=GetTrimBounds(Operands, Frame, 0.0, Depth),
        valid=True,
    )
    Middle = PlaneVector(
        LeftCenter[0] / 2 + RightCenter[0] / 2,
        LeftCenter[1] / 2 + RightCenter[1] / 2,
    )
    return Model, Summary, PlacePrismPoint(Frame, Middle, Depth / 2)
