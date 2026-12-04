from convert.adapters.Fusion.Native.Graph.ExtrudeContext import ExtrudeContext
from convert.adapters.Fusion.Native.Graph.GraphChecks import (
    LinkedNodes,
    RequireFields,
    ResolveField,
    SameNodes,
)
from convert.adapters.Fusion.Native.Graph.IntegerValue import IntegerValue
from convert.adapters.Fusion.Native.Graph.NativeGraph import NativeGraph
from convert.adapters.Fusion.Native.Graph.NativeNode import NativeNode
from convert.adapters.Fusion.Native.Moves.CheckMoveAux import ReadMoveBody
from convert.Formats.Fusion.BrepCodec.Journal.Geometry.BodyNode import BodyNode
from convert.Formats.Fusion.BrepCodec.Journal.Planar.MakeLiveTable import MakeLiveTable
from convert.Formats.Fusion.Holes.HoleIntentProof import HoleIntentProof
from convert.Formats.Fusion.DocumentCodec.Model.DocumentModel import DocumentModel
from convert.Formats.Fusion.SegmentCodec.Features.Model.LocalRef import LocalRef
from convert.Formats.Fusion.BrepCodec.Journal.Planar.RequireLive import RequireLive


# component anchor serializer and predecessor state must identify one exact historical source body before selection recipes can resolve
def HoleSourceOwner(
    Model: DocumentModel,
    Graph: NativeGraph,
    Context: ExtrudeContext,
    Feature: NativeNode,
) -> HoleIntentProof:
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
    Origins = LinkedNodes(Graph, Feature, "rDRMultipleOrigins")
    Targets = LinkedNodes(Graph, Feature, "targetDataRefs")
    if (
        len(Origins) != 1
        or Origins[0].ClassName != "DRPoint"
        or len(Targets) != 1
        or Targets[0].ClassName != "ModelDataRef"
    ):
        raise ValueError("Hole intent requires one exact origin and whole body target")
    Origin, Target = Origins[0], Targets[0]
    AxisValue = ResolveField(Graph, Feature, "rDRNormal", "DRVector")
    BackendNodes = LinkedNodes(Graph, Target, "dataRefs")
    PointNodes = LinkedNodes(Graph, Origin, "dataRefs")
    AxisNodes = LinkedNodes(Graph, AxisValue, "dataRefs")
    if tuple(len(Value) for Value in (BackendNodes, PointNodes, AxisNodes)) != (
        1,
        1,
        1,
    ) or tuple(
        Value[0].ClassName for Value in (BackendNodes, PointNodes, AxisNodes)
    ) != (
        "DRBody",
        "BrepRef",
        "BrepRef",
    ):
        raise ValueError("Hole selected reference backends are incompatible")
    Start = IntegerValue(Feature.Fields["startModelHS"])
    EndState = IntegerValue(Feature.Fields["endModelHS"])
    if (
        not 0 <= Start < EndState == History.Stream.CurrentStateId
        or IntegerValue(Context.Extrude.Fields["endModelHS"]) != Start
    ):
        raise ValueError("Hole predecessor and terminal journal states disagree")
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
        raise ValueError("Hole selected predecessor body handle or placement disagrees")
    return HoleIntentProof(
        Context,
        Feature,
        Origin,
        AxisValue,
        Target,
        BackendNodes[0],
        PointNodes[0],
        AxisNodes[0],
        History,
        Table,
        Slots[0],
    )
