from convert.adapters.Fusion.Native.Graph.ExtrudeContext import ExtrudeContext
from convert.adapters.Fusion.Native.Graph.GraphChecks import (
    EmptyFields,
    LinkedNodes,
    RequireFields,
    ResolveField,
)
from convert.adapters.Fusion.Native.Graph.GraphValues import (
    CheckIdentity,
    MappingItems,
    NumberValue,
)
from convert.adapters.Fusion.Native.Graph.NativeGraph import NativeGraph
from convert.adapters.Fusion.Native.Graph.NativeNode import NativeNode
from convert.Formats.Fusion.SegmentCodec.Features.Model.LocalRef import LocalRef


# live offset nodes must retain exact local ownership health cache transforms and reciprocal predecessor timestamps
def CheckOffsetNode(
    Graph: NativeGraph,
    Context: ExtrudeContext,
    OffsetValue: NativeNode,
    Distance: NativeNode,
    Target: NativeNode,
    Backend: NativeNode,
) -> None:
    Parent = ResolveField(Graph, Context.Fragment, "rNodes", "DcNodes")
    Component = Graph.OneClass("DcComponent")
    Predecessors = (
        (Component, OffsetValue, Target, Distance),
        (),
        (Backend,),
        (Context.Extrude,),
    )
    for NodeValue, Expected in zip(
        (OffsetValue, Distance, Target, Backend),
        Predecessors,
        strict=True,
    ):
        RequireFields(
            NodeValue,
            {
                "rParent": LocalRef(Parent.ObjectId),
                "isActive": True,
                "isEdited": False,
                "isEliminated": False,
                "rGroupRepresentative": None,
                "rParentFeature": (
                    None if NodeValue is OffsetValue else LocalRef(OffsetValue.ObjectId)
                ),
            },
        )
        if NodeValue is not Distance:
            Status = ResolveField(Graph, NodeValue, "status", "DcStatus")
            RequireFields(Status, {"statusType": 0})
            EmptyFields(Status, ("statusCodes",))
        Update = ResolveField(
            Graph, NodeValue, "rDynamicUpdateData", "DynamicUpdateData"
        )
        RequireFields(
            Update,
            {
                "rOwnerNode": LocalRef(NodeValue.ObjectId),
                "xRefPredecessorsHash": 0,
                "isBodyOK": NodeValue is not Distance,
                "isPredecessorOK": NodeValue is not Distance,
            },
        )
        Actual = MappingItems(Update.Fields["predecessors"])
        ExpectedMap = {
            LocalRef(Value.ObjectId): ResolveField(
                Graph, Value, "rDynamicUpdateData", "DynamicUpdateData"
            ).Fields["timeStamp"]
            for Value in Expected
        }
        if (
            len(Actual) != len(ExpectedMap)
            or {Value.First: Value.Second for Value in Actual} != ExpectedMap
        ):
            raise ValueError(
                "Native Offset dynamic predecessor identities or stamps disagree"
            )
        Bodies = MappingItems(Update.Fields["bodies"])
        ExpectedBodies: dict[object, object] = {}
        if (
            len(Bodies) != len(ExpectedBodies)
            or {Value.First: Value.Second for Value in Bodies} != ExpectedBodies
        ):
            raise ValueError("Native Offset dynamic body ownership disagrees")
        if NumberValue(Update.Fields["timeStamp"]) <= 0:
            raise ValueError("Native Offset dynamic timestamp is invalid")
    for Owner in (Target,):
        Cache = LinkedNodes(Graph, Owner, "caches")[0]
        RequireFields(Cache, {"progenitor": None})
        CheckIdentity(Cache.Fields["rCachedGeometry"])
        CheckIdentity(Cache.Fields["sketchTransf"])
    Progenitor = ResolveField(Graph, OffsetValue, "rProgenitorTable", "ProgenitorTable")
    RequireFields(Progenitor, {"tagId": 1, "rParent": None})
    EmptyFields(Progenitor, ("ProgenitorTagVec",))
