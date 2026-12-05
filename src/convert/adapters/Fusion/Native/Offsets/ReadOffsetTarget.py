from convert.adapters.Fusion.Native.Graph.ExtrudeContext import ExtrudeContext
from convert.adapters.Fusion.Native.Graph.GraphChecks import (
    LinkedNodes,
    RequireFields,
    ResolveField,
    SameNodes,
)
from convert.adapters.Fusion.Native.Graph.GraphValues import ObjectFields
from convert.adapters.Fusion.Native.Graph.IntegerValue import IntegerValue
from convert.adapters.Fusion.Native.Graph.NativeGraph import NativeGraph
from convert.adapters.Fusion.Native.Graph.NativeNode import NativeNode
from convert.adapters.Fusion.Native.Moves.CheckMoveAux import ReadMoveBody
from convert.Formats.Fusion.BrepCodec.Journal.Geometry.BodyNode import BodyNode
from convert.Formats.Fusion.BrepCodec.Journal.JournalModel import JournalModel
from convert.Formats.Fusion.BrepCodec.Journal.Planar.LiveTable import LiveTable
from convert.Formats.Fusion.BrepCodec.Journal.Planar.MakeLiveTable import MakeLiveTable
from convert.Formats.Fusion.BrepCodec.Journal.Planar.RequireLive import RequireLive
from convert.Formats.Fusion.DocumentCodec.Model.DocumentModel import DocumentModel
from convert.Formats.Fusion.SegmentCodec.Features.Model.LocalRef import LocalRef


# the exact source body and journal state close before any selected face is interpreted
def ReadOffsetBody(
    Model: DocumentModel,
    Graph: NativeGraph,
    Context: ExtrudeContext,
    Feature: NativeNode,
) -> tuple[JournalModel, LiveTable, int]:
    History, Handle = ReadMoveBody(Model, Graph, Context)
    RequireFields(
        Context.DcBody,
        {
            "rParent": LocalRef(Context.Fragment.ObjectId),
            "rOwnFeature": LocalRef(Context.Extrude.ObjectId),
            "bodyUuid": Context.BodyNode.Fields["persistentId"],
            "isEliminated": False,
        },
    )
    SameNodes((Context.DcBody,), LinkedNodes(Graph, Context.Fragment, "dcBodies"))
    Start = IntegerValue(Feature.Fields["startModelHS"])
    EndState = IntegerValue(Feature.Fields["endModelHS"])
    if (
        not 0
        <= Start
        < EndState
        == History.Stream.CurrentStateId
        == History.Stream.MaxStateId
        or IntegerValue(Context.Extrude.Fields["endModelHS"]) != Start
    ):
        raise ValueError("Offset predecessor and terminal journal states disagree")
    Table = MakeLiveTable(History, Start)
    Slots = tuple(
        Index
        for Index in Table.LiveSlots
        if isinstance(Table.Entities[Index], BodyNode)
    )
    if (
        len(Slots) != 1
        or RequireLive(Table, Slots[0], BodyNode).Prefix.EntityTag != Handle
        or RequireLive(Table, Slots[0], BodyNode).TransformRef != -1
    ):
        raise ValueError("Offset predecessor body handle or placement disagrees")
    return History, Table, Slots[0]


# a selected face backend must retain its exact component scope source body and owning feature
def ReadOffsetRef(
    Model: DocumentModel,
    Graph: NativeGraph,
    Context: ExtrudeContext,
    Feature: NativeNode,
) -> tuple[NativeNode, NativeNode]:
    Targets = LinkedNodes(Graph, Feature, "targetDataRefs")
    if len(Targets) != 1 or Targets[0].ClassName != "ModelDataRef":
        raise ValueError("Offset requires exactly one local face selection")
    Target = Targets[0]
    Backends = LinkedNodes(Graph, Target, "dataRefs")
    if len(Backends) != 1 or Backends[0].ClassName != "BrepRef":
        raise ValueError("Offset selected face requires a typed brep backend")
    Backend = Backends[0]
    for NodeValue in (Target, Backend):
        RequireFields(
            NodeValue,
            {
                "rParentFeature": LocalRef(Feature.ObjectId),
                "trackingType": 16,
                "updateFlag": 0,
                "xRefAssetHash": 0,
            },
        )
    RequireFields(Target, {"rOwnerOccurrence": None, "rTargetOccurrence": None})
    SameNodes(LinkedNodes(Graph, Target, "refBodies"), ())
    RequireFields(
        Backend, {"bDirReversedAgainstRefEntity": False, "bAlwaysRecompute": False}
    )
    SameNodes(LinkedNodes(Graph, Backend, "refBodies"), (Context.DcBody,))
    if ObjectFields(Backend.Fields["rScope"]) != {
        "assetId": Model.Asset.AssetId,
        "scopeEntityIdentifier": Context.Component.Fields["persistentId"],
        "scopeIdType": 2,
        "segmentId": 0,
    }:
        raise ValueError("Offset recipe scope differs from its owned component")
    SameNodes((Backend,), Graph.ByClass("BrepRef"))
    SameNodes(
        (ResolveField(Graph, Backend, "rRecipe", "ASMRecipe"),),
        Graph.ByClass("ASMRecipe"),
    )
    return Target, Backend
