from convert.adapters.Fusion.Native.Rectangle.RectGeometry import RectGeometry
from convert.adapters.Fusion.Native.Graph.NativeGraph import NativeGraph
from convert.adapters.Fusion.Native.Mirrors.MirrorProof import MirrorProof
from convert.Formats.Fusion.BrepCodec.Journal.Snapshot.GeometryState import (
    GeometryState,
)
from convert.adapters.Fusion.Native.Graph.ExtrudeContext import ExtrudeContext
from convert.Formats.Fusion.DocumentCodec.Model.DocumentModel import DocumentModel
from convert.adapters.Fusion.Native.Graph.GraphValues import NumberValue
from convert.adapters.Fusion.Native.Holes.Snapshot.ReadCacheSlots import ReadCacheSlots
from convert.adapters.Fusion.Native.Mirrors.Snapshot.CheckMirrSheet import (
    CheckMirrSheet,
)
from convert.adapters.Fusion.Native.Mirrors.Snapshot.ReadMirrRoots import ReadMirrRoots
from convert.adapters.Fusion.Native.Moves.CheckMoveAux import ReadMoveSnap
from convert.adapters.Fusion.Native.SignedPrism.ReadSignedBody import CheckCuboid
from convert.adapters.Fusion.Native.SignedPrism.CheckSignedTags import (
    CheckEdgeTags,
    SelectedCurves,
)
from convert.Formats.Fusion.BrepCodec.Journal.Planar.LiveTable import LiveTable
from convert.Formats.Fusion.BrepCodec.Journal.Planar.ReadPlacedBody import (
    ReadPlacedBody,
)
from convert.Formats.Fusion.BrepCodec.Journal.Geometry.BodyNode import BodyNode
from convert.Formats.Fusion.BrepCodec.Models.BrepHeader import BrepHeader


# every snapshot record belongs to one checked source solid or one checked profile sheet without shared ownership
def CheckMirrSnap(
    Model: DocumentModel,
    Graph: NativeGraph,
    Context: ExtrudeContext,
    Proof: MirrorProof,
    Shape: RectGeometry,
) -> tuple[GeometryState, LiveTable, tuple[frozenset[int], ...]]:
    Snapshot = ReadMoveSnap(Model)
    ReadMirrRoots(Model, Graph, Context, Proof, Snapshot)
    if Snapshot.Header != BrepHeader(
        23200, 5, 2, 10, 1e-6, 1e-10, Snapshot.Header.IntWidth
    ) or Snapshot.Header.IntWidth not in (4, 8):
        raise ValueError("Mirror snapshot header is outside the documented profile")
    Slots = tuple(range(len(Snapshot.Entities)))
    Table = LiveTable(0, Snapshot.Entities, Slots, Slots, Slots)
    Roots = tuple(
        Index
        for Index, Value in enumerate(Snapshot.Entities)
        if isinstance(Value, BodyNode)
    )
    if Roots != (1, 2, 3, 4):
        raise ValueError("Mirror snapshot has unexpected body roots")
    Roles = tuple(ReadCacheSlots(Snapshot, RootRef) for RootRef in Roots)
    if any(
        First.intersection(Second)
        for Index, First in enumerate(Roles)
        for Second in Roles[Index + 1 :]
    ) or set().union({0}, *Roles) != set(Slots):
        raise ValueError("Mirror snapshot roles share records or leave unowned records")
    Height = NumberValue(Context.Along.Fields["value"])
    Lower = (Shape.BasePoint[0] / 10, Shape.BasePoint[1] / 10, 0.0)
    Upper = (
        (Shape.BasePoint[0] + Shape.Width) / 10,
        (Shape.BasePoint[1] + Shape.Depth) / 10,
        Height,
    )
    for RootRef in (1, 2):
        _ = CheckCuboid(Table, ReadPlacedBody(Table, RootRef), Lower, Upper)
    _ = CheckMirrSheet(Table, 3, Shape, 0.0, True)
    _ = CheckMirrSheet(Table, 4, Shape, 0.0, False)
    CheckEdgeTags(Table, SelectedCurves(Shape), Height, 8)
    return Snapshot, Table, Roles
