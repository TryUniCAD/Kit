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


# live scale nodes must retain exact local ownership health cache transforms and reciprocal predecessor timestamps
def CheckScaleNodes(
    Graph: NativeGraph,
    Context: ExtrudeContext,
    ScaleValue: NativeNode,
    Factor: NativeNode,
    Target: NativeNode,
    Backend: NativeNode,
    Descriptor: NativeNode,
    Center: NativeNode,
) -> None:
    Parent = ResolveField(Graph, Context.Fragment, "rNodes", "DcNodes")
    Component = Graph.OneClass("DcComponent")
    Predecessors = (
        (Component, ScaleValue, Factor, Target, Center),
        (),
        (Backend,),
        (Context.Extrude,),
        (Descriptor,),
        (Descriptor,),
    )
    for NodeValue, Expected in zip(
        (ScaleValue, Factor, Target, Backend, Descriptor, Center),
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
                    None if NodeValue is ScaleValue else LocalRef(ScaleValue.ObjectId)
                ),
            },
        )
        if NodeValue is not Factor:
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
                "isBodyOK": NodeValue is not Factor,
                "isPredecessorOK": NodeValue is not Factor,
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
                "Native Scale dynamic predecessor identities or stamps disagree"
            )
        Bodies = MappingItems(Update.Fields["bodies"])
        ExpectedBodies = (
            {
                Context.BodyNode.Fields["persistentId"]: ResolveField(
                    Graph, Context.Extrude, "rDynamicUpdateData", "DynamicUpdateData"
                ).Fields["timeStamp"]
            }
            if NodeValue is Backend
            else {}
        )
        if (
            len(Bodies) != len(ExpectedBodies)
            or {Value.First: Value.Second for Value in Bodies} != ExpectedBodies
        ):
            raise ValueError("Native Scale dynamic body ownership disagrees")
        if NumberValue(Update.Fields["timeStamp"]) <= 0:
            raise ValueError("Native Scale dynamic timestamp is invalid")
    for Owner in (Target, Center):
        Cache = LinkedNodes(Graph, Owner, "caches")[0]
        RequireFields(Cache, {"progenitor": None})
        CheckIdentity(Cache.Fields["rCachedGeometry"])
        CheckIdentity(Cache.Fields["sketchTransf"])
    Progenitor = ResolveField(Graph, ScaleValue, "rProgenitorTable", "ProgenitorTable")
    RequireFields(Progenitor, {"tagId": 1, "rParent": None})
    EmptyFields(Progenitor, ("ProgenitorTagVec",))
