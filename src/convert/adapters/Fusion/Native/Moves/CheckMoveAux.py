from convert.adapters.Fusion.Native.Graph.ExtrudeContext import ExtrudeContext
from convert.adapters.Fusion.Native.Graph.GraphChecks import (
    LinkedNodes,
    RequireFields,
    ResolveField,
    SameNodes,
    SameNumbers,
)
from convert.adapters.Fusion.Native.Graph.GraphValues import (
    MappingItems,
    NumberValue,
    ObjectFields,
    PointCoords,
    TextValue,
)
from convert.adapters.Fusion.Native.Graph.IntegerValue import IntegerValue
from convert.adapters.Fusion.Native.Graph.NativeGraph import NativeGraph
from convert.adapters.Fusion.Native.Graph.NativeNode import NativeNode
from convert.adapters.Fusion.Native.Moves.CheckMoveGraph import MoveGraphProof
from convert.adapters.Fusion.Native.Policy.CheckAuxiliary import CheckSceneRefs
from convert.adapters.Fusion.Native.Policy.CheckMassCache import CheckBoxInertia
from convert.adapters.Fusion.Native.Rectangle.RectGeometry import RectGeometry
from convert.adapters.Fusion.Native.Rectangle.CurveTags import CurveTag
from convert.adapters.Fusion.Native.SignedPrism.CheckSignedTags import ReadFeatureTags
from convert.adapters.Fusion.Native.SignedPrism.ReadSignedBody import CheckCuboid
from convert.adapters.Fusion.Native.DraftedRectangle.CheckDraftCache import (
    CheckDraftCache,
)
from convert.adapters.Fusion.Native.DraftedRectangle.ReadDraftSheets import (
    ReadDraftSheets,
)
from convert.Formats.Fusion.BrepCodec.Journal.EmitJournal import EmitJournal
from convert.Formats.Fusion.BrepCodec.Journal.JournalModel import JournalModel
from convert.Formats.Fusion.BrepCodec.Journal.Geometry.BodyNode import BodyNode
from convert.Formats.Fusion.BrepCodec.Journal.Planar.LiveTable import LiveTable
from convert.Formats.Fusion.BrepCodec.Journal.Planar.MakeLiveTable import MakeLiveTable
from convert.Formats.Fusion.BrepCodec.Journal.Planar.ReadPlacedBody import (
    ReadPlacedBody,
)
from convert.Formats.Fusion.BrepCodec.Journal.Snapshot.GeometryState import (
    GeometryState,
)
from convert.Formats.Fusion.BrepCodec.Journal.Snapshot.ReadGeometry import ReadGeometry
from convert.Formats.Fusion.DocumentCodec.Auxiliary.PrismSnapshot.Models.PrismSnapshot import (
    PrismSnapshot,
)
from convert.Formats.Fusion.DocumentCodec.Auxiliary.PrismSnapshot.EmitPrismSnap import (
    EmitPrismSnap,
)
from convert.Formats.Fusion.DocumentCodec.Model.DocumentModel import DocumentModel
from convert.Formats.Fusion.Moves.MoveAsmHistory import CheckMoveCache
from convert.Formats.Fusion.SegmentCodec.Features.Model.LocalRef import LocalRef
from interchange.brep.Topology.BrepModel import BrepModel


# the live translated journal and source tool snapshot have distinct exact owners and cannot substitute for each other
def CheckMoveAux(
    Model: DocumentModel,
    Graph: NativeGraph,
    Context: ExtrudeContext,
    MoveValue: NativeNode,
    Shape: RectGeometry,
    Proof: MoveGraphProof,
    SourceGeometry: BrepModel,
    ResultGeometry: BrepModel,
) -> dict[str, object]:
    History, Handle = ReadMoveBody(Model, Graph, Context)
    StartState = IntegerValue(MoveValue.Fields["startModelHS"])
    EndState = IntegerValue(MoveValue.Fields["endModelHS"])
    CheckMoveRecipe(History, StartState, Handle, Proof.RecipeName)
    Ordinal, Names = CheckMoveCache(
        EmitJournal(History),
        StartState,
        EndState,
        Handle,
        frozenset((Handle,)),
        SourceGeometry,
        ResultGeometry,
        tuple(CurveTag(Value) for Value in Shape.LineNodes),
    )
    Snapshot = ReadMoveSnap(Model)
    CheckDraftCache(Graph, Context, Model, Snapshot)
    Slots = tuple(range(len(Snapshot.Entities)))
    Table = LiveTable(EndState, Snapshot.Entities, Slots, Slots, Slots)
    Solid = ReadPlacedBody(Table, 1)
    Depth = NumberValue(Context.Along.Fields["value"])
    _ = CheckCuboid(
        Table,
        Solid,
        (Shape.BasePoint[0] / 10, Shape.BasePoint[1] / 10, 0.0),
        (
            (Shape.BasePoint[0] + Shape.Width) / 10,
            (Shape.BasePoint[1] + Shape.Depth) / 10,
            Depth,
        ),
    )
    Regions, Retired = ReadDraftSheets(Snapshot, Table, Solid, Shape)
    CheckMoveMass(Context, Shape, Proof)
    CheckMoveExtras(Model, Graph)
    return {
        "fusion.asm_body_ordinal": Ordinal,
        "fusion.asm_body_handle": Handle,
        "fusion.move.asm_nested_names": Names,
        "fusion.move.start_model_history_state": StartState,
        "fusion.move.end_model_history_state": EndState,
        "fusion.snapshot.root_count": Snapshot.Header.RootCount,
        "fusion.snapshot.current_regions": len(Regions),
        "fusion.snapshot.retired_record_count": len(Retired),
        "fusion.read_only": True,
    }


# one reciprocal live body map must select the sole history part and its exact original body handle
def ReadMoveBody(
    Model: DocumentModel, Graph: NativeGraph, Context: ExtrudeContext
) -> tuple[JournalModel, int]:
    SameNodes((Context.BodyNode,), Graph.ByClass("Body"))
    SameNodes((Context.DcBody,), Graph.ByClass("DcBody"))
    Bodies = ResolveField(Graph, Context.Component, "rBodies", "Bodies")
    SameNodes((Context.BodyNode,), LinkedNodes(Graph, Bodies, "children"))
    SameNodes((Context.BodyNode,), LinkedNodes(Graph, Bodies, "groupChildren"))
    RequireFields(Bodies, {"rParent": LocalRef(Context.Component.ObjectId)})
    RequireFields(
        Context.BodyNode,
        {
            "rParent": LocalRef(Bodies.ObjectId),
            "rGroupParent": LocalRef(Bodies.ObjectId),
            "isVisible": True,
            "isSelectable": True,
            "opacity": 1.0,
        },
    )
    if MappingItems(Context.BodyNode.Fields["faceVisualMaterialByAttrTagID"]):
        raise ValueError("Native Move face material overrides are unsupported")
    Serializer = ResolveField(Graph, Bodies, "rBRepSerializer", "BRepHistorySerializer")
    SameNodes((Serializer,), Graph.ByClass("BRepHistorySerializer"))
    RequireFields(Serializer, {"rBodies": LocalRef(Bodies.ObjectId), "rBody": None})
    Entries = MappingItems(Serializer.Fields["mapBodyId"])
    if (
        len(Entries) != 1
        or Entries[0].Second != Context.BodyNode.ObjectId
        or len(Model.Bodies) != 1
        or Model.Bodies[0].PartName
        != "Breps.BlobParts/" + TextValue(Serializer.Fields["partName"])
    ):
        raise ValueError(
            "Native Move live serializer does not own its exact selected body"
        )
    History = Model.Bodies[0].History
    if not isinstance(History, JournalModel):
        raise ValueError("Native Move requires fully typed journal history")
    RequireFields(
        Context.BodyNode,
        {"bodyType": 2, "rOwningDeriveFeature": None, "overriddenBody": None},
    )
    return History, IntegerValue(Entries[0].First)


# the selected source recipe must name the actual predecessor body tag in its historical state
def CheckMoveRecipe(
    History: JournalModel, StateId: int, Handle: int, RecipeName: str
) -> None:
    Table = MakeLiveTable(History, StateId)
    Bodies = tuple(
        Index
        for Index in Table.LiveSlots
        if isinstance(Table.Entities[Index], BodyNode)
    )
    if len(Bodies) != 1:
        raise ValueError("Native Move predecessor does not own exactly one body")
    BodyValue = Table.Entities[Bodies[0]]
    if not isinstance(BodyValue, BodyNode) or BodyValue.Prefix.EntityTag != Handle:
        raise ValueError("Native Move predecessor body key differs from its serializer")
    TagValue = ReadFeatureTags(Table).get(Bodies[0])
    if TagValue is None or (
        TagValue.PrimaryId,
        TagValue.SecondaryId,
        TagValue.OperationIds,
        TagValue.ApproachId,
    ) != (RecipeName, 7, (), 0):
        raise ValueError(
            "Native Move target recipe differs from its predecessor body name"
        )


# specialized and generic snapshot forms retain the same fully typed source cache roles
def ReadMoveSnap(Model: DocumentModel) -> GeometryState:
    if len(Model.Snapshots) != 1:
        raise ValueError("Native Move requires exactly one source cache snapshot")
    Snapshot = Model.Snapshots[0].Snapshot
    if isinstance(Snapshot, PrismSnapshot):
        return ReadGeometry(EmitPrismSnap(Snapshot))
    if isinstance(Snapshot, GeometryState):
        return Snapshot
    raise ValueError("Native Move snapshot has an unsupported typed representation")


# final physical caches must measure the translated body including origin based tensor terms
def CheckMoveMass(
    Context: ExtrudeContext, Shape: RectGeometry, Proof: MoveGraphProof
) -> None:
    Lengths = (
        Shape.Width / 10,
        Shape.Depth / 10,
        NumberValue(Context.Along.Fields["value"]),
    )
    Center = (
        Shape.BasePoint[0] / 10 + Lengths[0] / 2 + Proof.Shift.x / 10,
        Shape.BasePoint[1] / 10 + Lengths[1] / 2 + Proof.Shift.y / 10,
        Lengths[2] / 2 + Proof.Shift.z / 10,
    )
    Volume = Lengths[0] * Lengths[1] * Lengths[2]
    AreaValue = 2 * (
        Lengths[0] * Lengths[1] + Lengths[0] * Lengths[2] + Lengths[1] * Lengths[2]
    )
    Cache = ObjectFields(Context.BodyNode.Fields["cache"])
    SameNumbers(
        (NumberValue(Cache["volume"]), NumberValue(Cache["area"])), (Volume, AreaValue)
    )
    SameNumbers(PointCoords(Cache["cog"]), Center)
    CheckBoxInertia(Context, Lengths, Center)
    if any(
        Value != -1.0
        for Value in ObjectFields(Context.BodyNode.Fields["massProperties"]).values()
    ):
        raise ValueError("Native Move body mass overrides are unsupported")


# display references and empty configuration payloads must retain their exact declared native owners
def CheckMoveExtras(Model: DocumentModel, Graph: NativeGraph) -> None:
    if (
        Model.Meshes
        or Model.Forms
        or Model.Images
        or Model.Graphics is None
        or Model.Graphics.MeshSlack
        or Model.Graphics.FusionSlack
    ):
        raise ValueError("Native Move auxiliary data retains unsupported payloads")
    CheckSceneRefs(Graph, Model.Graphics)
    Expected: set[tuple[str, str]] = set()
    for KindValue, ClassName in (
        ("table", "DesignConfigurationTableSerializerTrigger"),
        ("rule", "DesignConfigurationRuleSerializerTrigger"),
    ):
        Trigger = Graph.OneClass(ClassName)
        if set(Trigger.Fields) != {"partName"}:
            raise ValueError("Native Move configuration trigger has unknown fields")
        Expected.add(
            (
                "DesignConfigurationTable.BlobParts/"
                + TextValue(Trigger.Fields["partName"]),
                KindValue,
            )
        )
    if (
        len(Model.Configurations) != 2
        or {(Value.Name, Value.KindValue) for Value in Model.Configurations} != Expected
    ):
        raise ValueError(
            "Native Move configuration parts disagree with their serializer triggers"
        )
