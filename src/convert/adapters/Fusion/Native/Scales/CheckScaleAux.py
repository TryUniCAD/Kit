from convert.adapters.Fusion.Native.DraftedRectangle.CheckDraftCache import (
    CheckDraftCache,
)
from convert.adapters.Fusion.Native.DraftedRectangle.ReadDraftSheets import (
    ReadDraftSheets,
)
from convert.adapters.Fusion.Native.Graph.ExtrudeContext import ExtrudeContext
from convert.adapters.Fusion.Native.Graph.GraphChecks import (
    LinkedNodes,
    RequireFields,
    ResolveField,
    SameNodes,
)
from convert.adapters.Fusion.Native.Graph.GraphValues import CheckIdentity, NumberValue
from convert.adapters.Fusion.Native.Graph.IntegerValue import IntegerValue
from convert.adapters.Fusion.Native.Graph.NativeGraph import NativeGraph
from convert.adapters.Fusion.Native.Graph.NativeNode import NativeNode
from convert.adapters.Fusion.Native.Moves.CheckMoveAux import (
    CheckMoveExtras,
    ReadMoveBody,
    ReadMoveSnap,
)
from convert.adapters.Fusion.Native.Rectangle.RectGeometry import RectGeometry
from convert.adapters.Fusion.Native.Scales.CheckScaleCache import CheckScaleCache
from convert.adapters.Fusion.Native.Scales.CheckScaleMass import CheckScaleMass
from convert.adapters.Fusion.Native.Scales.CheckScalePlane import CheckScalePlane
from convert.adapters.Fusion.Native.Scales.ScaleGraphProof import ScaleGraphProof
from convert.adapters.Fusion.Native.SignedPrism.ReadSignedBody import CheckCuboid
from convert.Formats.Fusion.BrepCodec.Journal.Planar.LiveTable import LiveTable
from convert.Formats.Fusion.BrepCodec.Journal.Planar.ReadPlacedBody import (
    ReadPlacedBody,
)
from convert.Formats.Fusion.DocumentCodec.Model.DocumentModel import DocumentModel
from interchange.brep.Topology.BrepModel import BrepModel


# current scaled history and the independent unscaled tool snapshot retain distinct complete auxiliary ownership proofs
def CheckScaleAux(
    Model: DocumentModel,
    Graph: NativeGraph,
    Context: ExtrudeContext,
    ScaleValue: NativeNode,
    Shape: RectGeometry,
    Proof: ScaleGraphProof,
    Geometry: BrepModel,
) -> dict[str, object]:
    History, Handle = ReadMoveBody(Model, Graph, Context)
    Ordinal = CheckScaleCache(
        Context, ScaleValue, Shape, Proof, History, Handle, Geometry
    )
    Snapshot = ReadMoveSnap(Model)
    CheckDraftCache(Graph, Context, Model, Snapshot)
    Slots = tuple(range(len(Snapshot.Entities)))
    Table = LiveTable(
        IntegerValue(ScaleValue.Fields["endModelHS"]),
        Snapshot.Entities,
        Slots,
        Slots,
        Slots,
    )
    Solid = ReadPlacedBody(Table, 1)
    _ = CheckCuboid(
        Table,
        Solid,
        (Shape.BasePoint[0] / 10, Shape.BasePoint[1] / 10, 0.0),
        (
            (Shape.BasePoint[0] + Shape.Width) / 10,
            (Shape.BasePoint[1] + Shape.Depth) / 10,
            NumberValue(Context.Along.Fields["value"]),
        ),
    )
    Regions, Retired = ReadDraftSheets(Snapshot, Table, Solid, Shape)
    CheckScaleMass(Context, Shape, Proof)
    CheckScalePlane(Graph, Context, ScaleValue)
    CheckMoveExtras(Model, Graph)
    Place = ResolveField(Graph, Context.SketchFeature, "rSketchPlaneMatrix", "DRMatrix")
    (Profile,) = LinkedNodes(Graph, Context.Extrude, "profileDataRefs")
    (Target,) = LinkedNodes(Graph, ScaleValue, "targetDataRefs")
    Center = ResolveField(Graph, ScaleValue, "refPoint", "DRPoint")
    Matrices = tuple(
        Cache
        for Owner in (Place, Profile, Target, Center)
        for Cache in LinkedNodes(Graph, Owner, "caches")
    )
    SameNodes(Matrices, Graph.ByClass("ETCachedMatrix3d"))
    for Cache in Matrices:
        RequireFields(Cache, {"progenitor": None})
        CheckIdentity(Cache.Fields["rCachedGeometry"])
        CheckIdentity(Cache.Fields["sketchTransf"])
    return {
        "fusion.asm_body_ordinal": Ordinal,
        "fusion.asm_body_handle": Handle,
        "fusion.scale.start_model_history_state": IntegerValue(
            ScaleValue.Fields["startModelHS"]
        ),
        "fusion.scale.end_model_history_state": IntegerValue(
            ScaleValue.Fields["endModelHS"]
        ),
        "fusion.snapshot.root_count": Snapshot.Header.RootCount,
        "fusion.snapshot.current_regions": len(Regions),
        "fusion.snapshot.retired_record_count": len(Retired),
        "fusion.read_only": True,
    }
