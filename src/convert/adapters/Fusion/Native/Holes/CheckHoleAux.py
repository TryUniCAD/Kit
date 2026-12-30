from convert.adapters.Fusion.Native.Graph.NativeGraph import NativeGraph
from convert.adapters.Fusion.Native.Holes.HoleGraphProof import HoleGraphProof
from convert.adapters.Fusion.Native.Holes.Snapshot.CheckHoleSheet import CheckHoleSheet
from convert.adapters.Fusion.Native.Holes.Snapshot.CheckHoleTool import CheckHoleTool
from convert.adapters.Fusion.Native.Holes.Snapshot.ReadHoleCache import ReadHoleCache
from convert.adapters.Fusion.Native.Moves.CheckMoveAux import (
    CheckMoveExtras,
    ReadMoveSnap,
)
from convert.adapters.Fusion.Native.Rectangle.RectGeometry import RectGeometry
from convert.adapters.Fusion.Native.SignedPrism.CheckSignedTags import (
    CheckEdgeTags,
    SelectedCurves,
)
from convert.adapters.Fusion.Native.SignedPrism.ReadSignedBody import CheckCuboid
from convert.Formats.Fusion.BrepCodec.Journal.Planar.BuildPlanarBody import (
    BuildPlanarBody,
)
from convert.Formats.Fusion.BrepCodec.Journal.Planar.LiveTable import LiveTable
from convert.Formats.Fusion.BrepCodec.Models.BrepHeader import BrepHeader
from convert.Formats.Fusion.DocumentCodec.Model.DocumentModel import DocumentModel


# all six cached tool support and source sheet roles must be independently measured and completely owned
def CheckHoleAux(
    Model: DocumentModel, Graph: NativeGraph, Proof: HoleGraphProof, Stock: RectGeometry
) -> dict[str, object]:
    Snapshot = ReadMoveSnap(Model)
    if (
        Snapshot.Header.RootCount not in (7, 8)
        or Snapshot.Header
        != BrepHeader(
            23200,
            Snapshot.Header.RootCount,
            2,
            10,
            1e-6,
            1e-10,
            Snapshot.Header.IntWidth,
        )
        or Snapshot.Header.IntWidth not in (4, 8)
    ):
        raise ValueError(
            "Native Hole snapshot is outside the measured six role profile"
        )
    Roles = ReadHoleCache(Model, Graph, Proof, Snapshot)
    Slots = tuple(range(len(Snapshot.Entities)))
    Table = LiveTable(
        Proof.Source.Table.StateId, Snapshot.Entities, Slots, Slots, Slots
    )
    CheckHoleTool(Table, Proof.Shape)
    Shape = Proof.Shape
    for RootRef in (2, 3):
        _ = CheckHoleSheet(Table, RootRef, Shape, Shape.Position.z, False)
    Original = BuildPlanarBody(Table, 4)
    Lower = (Shape.Origin.x / 10, Shape.Origin.y / 10, Shape.Origin.z / 10)
    Upper = (
        (Shape.Origin.x + Shape.Width) / 10,
        (Shape.Origin.y + Shape.Depth) / 10,
        (Shape.Origin.z + Shape.Height) / 10,
    )
    _ = CheckCuboid(Table, Original, Lower, Upper)
    _ = CheckHoleSheet(Table, 5, Shape, Shape.Origin.z, True)
    _ = CheckHoleSheet(Table, 6, Shape, Shape.Origin.z, False)
    CheckEdgeTags(
        Table,
        SelectedCurves(Stock, Native=True),
        Shape.Height / 10,
        6,
        SectionIds=Roles[6] if len(Roles) == 7 else None,
    )
    CheckEdgeTags(
        Proof.Source.Table, SelectedCurves(Stock, Native=True), Shape.Height / 10, 2
    )
    CheckMoveExtras(Model, Graph)
    return {
        "fusion.hole.snapshot_role_records": tuple(len(Value) for Value in Roles),
        "fusion.hole.snapshot_root_count": Snapshot.Header.RootCount,
        "fusion.hole.start_model_history_state": Proof.Source.Table.StateId,
        "fusion.hole.end_model_history_state": Proof.Source.History.Stream.CurrentStateId,
    }
