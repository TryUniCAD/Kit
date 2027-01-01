from convert.Formats.Fusion.EntityCodec.Model.ValueTypes import KEntityValue
from convert.adapters.Fusion.Native.Graph.GraphChecks import (
    EmptyFields,
    LinkedNodes,
    RequireFields,
    ResolveField,
    SameNodes,
)
from convert.adapters.Fusion.Native.Graph.GraphValues import (
    CheckIdentity,
    MappingItems,
    NumberValue,
)
from convert.adapters.Fusion.Native.Graph.NativeGraph import NativeGraph
from convert.adapters.Fusion.Native.Graph.NativeNode import NativeNode
from convert.adapters.Fusion.Native.Holes.HoleGraphProof import HoleGraphProof
from convert.Formats.Fusion.SegmentCodec.Features.Model.LocalRef import LocalRef


# dynamic stamps must identify every actual hole predecessor and the selected original body at its source state
def CheckHoleNodes(Graph: NativeGraph, Proof: HoleGraphProof) -> None:
    Source = Proof.Source
    Context = Source.Context
    Bindings = tuple(
        ResolveField(Graph, Source.Feature, NameValue, "DcDoubleParameter")
        for NameValue in ("rHoleDepth", "rHoleDiameter", "rTipAngle")
    )
    ToolValue = ResolveField(Graph, Source.Feature, "rHoleToolBody", "DcHoleToolBody")
    Nodes = (
        Source.Feature,
        Source.Target,
        Source.Backend,
        Source.Origin,
        Source.PointRef,
        Source.AxisValue,
        Source.AxisRef,
        *Bindings,
        ToolValue,
    )
    Expected = (
        (Graph.OneClass("DcComponent"), Source.Feature, Source.Target, ToolValue),
        (Source.Backend,),
        (Context.Extrude,),
        (Source.PointRef,),
        (Context.Extrude,),
        (Source.AxisRef,),
        (Context.Extrude,),
        (),
        (),
        (),
        (Source.Origin, Source.AxisValue, *Bindings),
    )
    for NodeValue, Predecessors in zip(Nodes, Expected, strict=True):
        Bodies = (
            {
                Context.BodyNode.Fields["persistentId"]: ResolveField(
                    Graph, Context.Extrude, "rDynamicUpdateData", "DynamicUpdateData"
                ).Fields["timeStamp"]
            }
            if NodeValue is Source.Backend
            else {}
        )
        CheckHoleStamp(
            Graph, NodeValue, Predecessors, Bodies, NodeValue not in Bindings
        )
    Progenitor = ResolveField(
        Graph, Source.Feature, "rProgenitorTable", "ProgenitorTable"
    )
    RequireFields(Progenitor, {"tagId": 1, "rParent": None})
    EmptyFields(Progenitor, ("ProgenitorTagVec",))
    Place = ResolveField(Graph, Context.SketchFeature, "rSketchPlaneMatrix", "DRMatrix")
    (Profile,) = LinkedNodes(Graph, Context.Extrude, "profileDataRefs")
    Matrices = tuple(
        Value
        for Owner in (Place, Profile, Source.Target, Source.Origin, Source.AxisValue)
        for Value in LinkedNodes(Graph, Owner, "caches")
    )
    SameNodes(Matrices, Graph.ByClass("ETCachedMatrix3d"))
    for Matrix in Matrices:
        RequireFields(Matrix, {"progenitor": None})
        CheckIdentity(Matrix.Fields["rCachedGeometry"])
        CheckIdentity(Matrix.Fields["sketchTransf"])


# reciprocal live input timestamps prevent stale cached status from qualifying a different modeling history
def CheckHoleStamp(
    Graph: NativeGraph,
    NodeValue: NativeNode,
    Predecessors: tuple[NativeNode, ...],
    Bodies: dict[KEntityValue, KEntityValue],
    Healthy: bool,
) -> None:
    Update = ResolveField(Graph, NodeValue, "rDynamicUpdateData", "DynamicUpdateData")
    RequireFields(
        Update,
        {
            "rOwnerNode": LocalRef(NodeValue.ObjectId),
            "xRefPredecessorsHash": 0,
            "isBodyOK": Healthy,
            "isPredecessorOK": Healthy,
        },
    )
    Expected = {
        LocalRef(Value.ObjectId): ResolveField(
            Graph, Value, "rDynamicUpdateData", "DynamicUpdateData"
        ).Fields["timeStamp"]
        for Value in Predecessors
    }
    Actual = MappingItems(Update.Fields["predecessors"])
    ActualBodies = MappingItems(Update.Fields["bodies"])
    if (
        len(Actual) != len(Expected)
        or {Value.First: Value.Second for Value in Actual} != Expected
        or len(ActualBodies) != len(Bodies)
        or {Value.First: Value.Second for Value in ActualBodies} != Bodies
        or NumberValue(Update.Fields["timeStamp"]) <= 0
    ):
        raise ValueError("Native Hole dynamic predecessor or body stamps differ")
