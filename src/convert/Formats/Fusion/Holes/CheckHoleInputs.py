from convert.adapters.Fusion.Native.Graph.GraphChecks import (
    LinkedNodes,
    RequireFields,
    ResolveField,
    SameNodes,
)
from convert.adapters.Fusion.Native.Graph.GraphValues import MappingItems
from convert.adapters.Fusion.Native.Graph.NativeGraph import NativeGraph
from convert.adapters.Fusion.Native.Moves.CheckMoveGraph import CheckMoveNode
from convert.Formats.Fusion.Holes.HoleIntentProof import HoleIntentProof
from convert.Formats.Fusion.SegmentCodec.Features.Model.LocalRef import LocalRef


# the complete hole child roster and current tool dependency stamps must bind every actual driving input before intent is projected
def CheckHoleInputs(Graph: NativeGraph, Proof: HoleIntentProof) -> None:
    Bindings = tuple(
        ResolveField(Graph, Proof.Feature, NameValue, "DcDoubleParameter")
        for NameValue in ("rHoleDiameter", "rHoleDepth", "rTipAngle")
    )
    ToolValue = ResolveField(Graph, Proof.Feature, "rHoleToolBody", "DcHoleToolBody")
    RequireFields(
        ToolValue,
        {
            "rHoleFeature": LocalRef(Proof.Feature.ObjectId),
            "rParent": Proof.Feature.Fields["rParent"],
        },
    )
    CheckMoveNode(Graph, ToolValue, Proof.Feature)
    SameNodes(
        LinkedNodes(Graph, Proof.Feature, "childNodes"),
        (
            Proof.Origin,
            Proof.AxisValue,
            Proof.Target,
            Proof.Backend,
            Proof.PointRef,
            Proof.AxisRef,
            ToolValue,
            *Bindings,
        ),
    )
    Update = ResolveField(Graph, ToolValue, "rDynamicUpdateData", "DynamicUpdateData")
    RequireFields(
        Update,
        {
            "rOwnerNode": LocalRef(ToolValue.ObjectId),
            "isBodyOK": True,
            "isPredecessorOK": True,
        },
    )
    Inputs = (Proof.Origin, Proof.AxisValue, *Bindings)
    Expected = {
        LocalRef(Value.ObjectId): ResolveField(
            Graph, Value, "rDynamicUpdateData", "DynamicUpdateData"
        ).Fields["timeStamp"]
        for Value in Inputs
    }
    Actual = MappingItems(Update.Fields["predecessors"])
    if (
        len(Actual) != len(Expected)
        or {Value.First: Value.Second for Value in Actual} != Expected
    ):
        raise ValueError(
            "Hole tool predecessors do not bind every current actual input"
        )
    for Value in Inputs:
        RequireFields(
            ResolveField(Graph, Value, "rDynamicUpdateData", "DynamicUpdateData"),
            {"rOwnerNode": LocalRef(Value.ObjectId)},
        )
