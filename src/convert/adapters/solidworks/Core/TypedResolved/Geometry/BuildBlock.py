from math import isclose as IsClose

from convert.Geometry.Extrude.Polygon.PolygonExtrude import BuildPrism
from convert.adapters.solidworks.Archive.Construction.Chamfers.ChmfPlan import (
    ChmfEdgePlan,
    ChmfPlan,
)
from convert.adapters.solidworks.Archive.Construction.Part.Equations.SizedPlan import (
    SizedPlan,
)
from convert.adapters.solidworks.Archive.Construction.Part.Neutral.BlindPlan import (
    BlindPlan,
)
from convert.adapters.solidworks.Core.Partition.PartMass import ReadPartMass
from interchange.brep.Topology.BrepModel import BrepModel
from interchange.geometry.Models.GeometryCurves import LineGeometry
from interchange.geometry.Models.Transform import KTransformIdentity, Transform
from interchange.geometry.Models.VectorPlane import PlaneVector
from interchange.geometry.Models.VectorSpace import SpaceVector
from interchange.Records.RecordTopology import TopologyCounts


# a prism requires one ordered closed loop in the plane perpendicular to the selected edge
def CloseBlock(Vertices: tuple[tuple[float, float], ...]) -> tuple[LineGeometry, ...]:
    Points = tuple(PlaneVector(*Value) for Value in Vertices)
    return tuple(
        LineGeometry(First, Other)
        for First, Other in zip(Points, Points[1:] + Points[:1], strict=True)
    )


# the cut removes an exact right triangle from the selected signed rectangular corner
def ChmfCutRing(
    EdgeValue: ChmfEdgePlan,
    DistanceMm: float,
    OtherMm: float,
) -> tuple[LineGeometry, ...]:
    Along = EdgeValue.EdgeAxis
    AxisU, AxisV = (Along + 1) % 3, (Along + 2) % 3
    Bounds = EdgeValue.BoundsValue
    Lower = tuple(Interval[0] * 1000.0 for Interval in Bounds)
    Upper = tuple(Interval[1] * 1000.0 for Interval in Bounds)
    Primary = EdgeValue.DistanceAxis
    Other = AxisV if Primary == AxisU else AxisU
    LegValues = {Primary: DistanceMm, Other: OtherMm}
    if any(
        not 0.0 < LegValues[AxisIndex] < Upper[AxisIndex] - Lower[AxisIndex]
        for AxisIndex in (AxisU, AxisV)
    ):
        raise ValueError("chamfer setbacks leave their actual incident stock faces")
    StockRing = (
        (Lower[AxisU], Lower[AxisV]),
        (Upper[AxisU], Lower[AxisV]),
        (Upper[AxisU], Upper[AxisV]),
        (Lower[AxisU], Upper[AxisV]),
    )
    CornerBits = EdgeValue.CornerBits
    Corner = StockRing[((0, 3), (1, 2))[CornerBits[AxisU]][CornerBits[AxisV]]]
    Index = StockRing.index(Corner)
    Clipped = tuple(
        ChmfClip(Corner, Neighbor, (LegValues[AxisU], LegValues[AxisV]))
        for Neighbor in (StockRing[Index - 1], StockRing[(Index + 1) % len(StockRing)])
    )
    return CloseBlock((*StockRing[:Index], *Clipped, *StockRing[Index + 1 :]))


# each setback travels along the original incident face toward its opposite edge
def ChmfClip(
    Corner: tuple[float, float],
    Neighbor: tuple[float, float],
    LegValues: tuple[float, float],
) -> tuple[float, float]:
    First, Other = (
        Coord + (Setback if EndValue > Coord else -Setback if EndValue < Coord else 0.0)
        for Coord, EndValue, Setback in zip(Corner, Neighbor, LegValues, strict=True)
    )
    return First, Other


# cyclic axes keep the clipped section right handed and preserve the signed lower edge station
def BlockSection(
    PlanValue: BlindPlan | ChmfPlan | SizedPlan,
) -> tuple[Transform, tuple[LineGeometry, ...], float]:
    if isinstance(PlanValue, (BlindPlan, SizedPlan)):
        Vertices = tuple(
            (First * 1000.0, Second * 1000.0)
            for First, Second in PlanValue.VerticesValue
        )
        return KTransformIdentity, CloseBlock(Vertices), PlanValue.DepthValue * 1000.0
    EdgeValue = PlanValue.EdgeValue
    Along = EdgeValue.EdgeAxis
    Lower, Upper = EdgeValue.BoundsValue[Along]
    AxisU, AxisV, AxisZ = (
        SpaceVector(*(float(Other == AxisIndex) for Other in range(3)))
        for AxisIndex in ((Along + 1) % 3, (Along + 2) % 3, Along)
    )
    FrameValue = Transform(
        SpaceVector(*(Lower * 1000.0 if Index == Along else 0.0 for Index in range(3))),
        AxisU,
        AxisV,
        AxisZ,
    )
    First = PlanValue.SetbackValue
    Second = PlanValue.OtherSetback
    Profile = ChmfCutRing(
        EdgeValue, First * 1000.0, (First if Second is None else Second) * 1000.0
    )
    return FrameValue, Profile, (Upper - Lower) * 1000.0


# independent moments of the linked planar shell must agree with the volume of the swept section
def BuildBlock(
    PlanValue: BlindPlan | ChmfPlan | SizedPlan, BodyId: str
) -> tuple[BrepModel, TopologyCounts, SpaceVector]:
    FrameValue, Profile, Depth = BlockSection(PlanValue)
    Reverse = isinstance(PlanValue, BlindPlan) and PlanValue.IsReversed
    Lower, Upper = (-Depth, 0.0) if Reverse else (0.0, Depth)
    Model, Volume, AreaValue, Bounds = BuildPrism(
        BodyId, FrameValue, Profile, Lower, Upper
    )
    Proof = ReadPartMass(Model, Bounds)
    if Proof is None or not IsClose(Proof.Volume, Volume, rel_tol=1e-10):
        raise ValueError("Generated block has inconsistent planar moments")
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
    return Model, Summary, SpaceVector(*Proof.Centroid)
