from convert.adapters.solidworks.Archive.Construction.Capsules.Sketch.BindCapRowsMut import (
    BindCapRowsMut,
)
from convert.adapters.solidworks.Archive.Construction.Capsules.Sketch.CapsuleGraph import (
    CapsuleGraph,
)
from convert.adapters.solidworks.Archive.Construction.Capsules.Sketch.MakeCapArc import (
    MakeCapArc,
)
from convert.adapters.solidworks.Archive.Construction.Capsules.Sketch.WireCapsuleMut import (
    WireCapsuleMut,
)
from convert.adapters.solidworks.Archive.Construction.Sketch.MakeRingLine import (
    MakeRingLine,
)
from convert.adapters.solidworks.Archive.Construction.Sketch.MakeRingPoint import (
    MakeRingPoint,
)
from convert.adapters.solidworks.Archive.Construction.Sketch.MakeSketchSeed import (
    MakeSketchSeed,
)
from convert.adapters.solidworks.Archive.Construction.Sketch.RequireProfile import (
    RequireProfile,
)
from convert.adapters.solidworks.Archive.Construction.Sketch.Validation.ReadRingPoint import (
    ReadRingPoint,
)
from convert.adapters.solidworks.Archive.Objects.ArchiveNode import ArchiveNode


# one ordered set of authored metre coordinates must supply both the profile boundary and its permanent point references
def MakeCapsule(
    Points: tuple[tuple[float, float], ...], ProfileValue: ArchiveNode
) -> CapsuleGraph:
    RequireProfile(ProfileValue)
    Positions = tuple(ReadRingPoint(Point) for Point in Points)
    if len(Positions) != 6 or len(set(Positions)) != len(Positions):
        raise ValueError(
            "capsule requires four distinct endpoints and two distinct centres"
        )
    Sketch = MakeSketchSeed(ProfileValue)
    PointValues = tuple(
        MakeRingPoint(Sketch, Position, Index)
        for Index, Position in enumerate(Positions)
    )
    Lines = tuple(MakeRingLine(Sketch, PointValues, Index) for Index in (0, 2))
    ArcsValue = (
        MakeCapArc(Sketch, PointValues, 1, 2, 5),
        MakeCapArc(Sketch, PointValues, 3, 0, 4),
    )
    Boundary = (Lines[0], ArcsValue[0], Lines[1], ArcsValue[1])
    Graph = CapsuleGraph(Sketch, PointValues, Lines, ArcsValue, Boundary)
    WireCapsuleMut(Graph)
    BindCapRowsMut(Graph)
    return Graph
