from convert.adapters.Fusion.Native.Graph.NativeNode import NativeNode
from convert.adapters.Fusion.Native.Graph.GraphChecks import (
    EmptyFields,
    LinkedNodes,
    RequireFields,
    ResolveField,
    SameNodes,
)
from convert.adapters.Fusion.Native.Graph.GraphValues import MappingItems, NumberValue
from convert.adapters.Fusion.Native.Graph.NativeGraph import NativeGraph
from convert.adapters.Fusion.Native.Graph.ExtrudeContext import ExtrudeContext
from convert.adapters.Fusion.Native.Rectangle.ReadRectEdges import ReadRectEdges
from convert.Formats.Fusion.SegmentCodec.Features.Model.LocalRef import LocalRef


# no status or dynamic update can be orphaned or disagree with the complete typed compute dependency graph
def CheckMirrNodes(Graph: NativeGraph, Context: ExtrudeContext) -> None:
    Parent = ResolveField(Graph, Context.Fragment, "rNodes", "DcNodes")
    Nodes = LinkedNodes(Graph, Parent, "children")
    Updates = tuple(
        ResolveField(Graph, Value, "rDynamicUpdateData", "DynamicUpdateData")
        for Value in Nodes
    )
    SameNodes(Updates, Graph.ByClass("DynamicUpdateData"))
    Statuses = tuple(
        ResolveField(Graph, Value, "status", "DcStatus")
        for Value in Nodes
        if "status" in Value.Fields
    )
    SameNodes(Statuses, Graph.ByClass("DcStatus"))
    Dependency = ResolveField(
        Graph, Context.Fragment, "rDependencyManager", "DcDependencyManager"
    )
    Edges = ReadRectEdges(Graph, Dependency.Fields["predecessorMap"])
    for NodeValue, Update in zip(Nodes, Updates, strict=True):
        CheckMirrNode(Graph, Context, NodeValue, Update, Parent, Edges)
    for Status in Statuses:
        RequireFields(Status, {"statusType": 0})
        EmptyFields(Status, ("statusCodes",))


# native update stamps must name the actual predecessor revisions including feature self revisions and body identities
def CheckMirrNode(
    Graph: NativeGraph,
    Context: ExtrudeContext,
    NodeValue: NativeNode,
    Update: NativeNode,
    Parent: NativeNode,
    Edges: set[tuple[int, int, int]],
) -> None:
    Owners = tuple(
        Value
        for Value in Graph.Nodes.values()
        if Value.SegmentId == 0
        and Graph.HasBase(Value, "DcFeature")
        and NodeValue in LinkedNodes(Graph, Value, "childNodes")
    )
    if len(Owners) > 1:
        raise ValueError("Mirror compute node has multiple feature owners")
    ExpectedOwner = LocalRef(Owners[0].ObjectId) if Owners else None
    RequireFields(
        NodeValue,
        {
            "rParentFeature": ExpectedOwner,
            "rParent": LocalRef(Parent.ObjectId),
            "isActive": True,
            "isEdited": False,
            "isEliminated": False,
            "rGroupRepresentative": None,
        },
    )
    IsScalar = NodeValue.ClassName in (
        "DcDoubleParameter",
        "DcIntParameter",
        "DcComponent",
    )
    RequireFields(
        Update,
        {
            "rOwnerNode": LocalRef(NodeValue.ObjectId),
            "xRefPredecessorsHash": 0,
            "isBodyOK": not IsScalar,
            "isPredecessorOK": not IsScalar,
        },
    )
    Preds = tuple(
        Graph.ResolveId(Second)
        for First, Second, KindValue in Edges
        if First == NodeValue.ObjectId and KindValue != 1024
    )
    if Graph.HasBase(NodeValue, "DcFeature"):
        Preds = (*Preds, NodeValue)
    elif NodeValue.ClassName == "EntityDataRef":
        Preds = (NodeValue,)
    Expected = {
        LocalRef(Value.ObjectId): ResolveField(
            Graph, Value, "rDynamicUpdateData", "DynamicUpdateData"
        ).Fields["timeStamp"]
        for Value in Preds
    }
    Actual = MappingItems(Update.Fields["predecessors"])
    if (
        len(Actual) != len(Expected)
        or {Value.First: Value.Second for Value in Actual} != Expected
    ):
        raise ValueError(
            "Mirror dynamic predecessor identities or revision stamps disagree"
        )
    Bodies = MappingItems(Update.Fields["bodies"])
    ExpectedBodies = (
        {
            Context.BodyNode.Fields["persistentId"]: ResolveField(
                Graph, Context.Extrude, "rDynamicUpdateData", "DynamicUpdateData"
            ).Fields["timeStamp"]
        }
        if NodeValue.ClassName == "DRBody"
        else {}
    )
    if (
        len(Bodies) != len(ExpectedBodies)
        or {Value.First: Value.Second for Value in Bodies} != ExpectedBodies
        or NumberValue(Update.Fields["timeStamp"]) <= 0
    ):
        raise ValueError("Mirror dynamic body ownership or timestamp disagrees")
