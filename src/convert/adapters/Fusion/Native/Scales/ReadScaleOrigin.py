from convert.adapters.Fusion.Native.Graph.ExtrudeContext import ExtrudeContext
from convert.adapters.Fusion.Native.Graph.GraphChecks import (
    EmptyFields,
    LinkedNodes,
    RequireFields,
    ResolveField,
)
from convert.adapters.Fusion.Native.Graph.GraphValues import PointCoords
from convert.adapters.Fusion.Native.Graph.NativeGraph import NativeGraph
from convert.adapters.Fusion.Native.Graph.NativeNode import NativeNode
from convert.Formats.Fusion.SegmentCodec.Features.Model.LocalRef import LocalRef


# canonical coordinates establish an origin only after its entity recipe and complete reciprocal component container identify the same point
def ReadScaleOrigin(
    Graph: NativeGraph, Context: ExtrudeContext, Descriptor: NativeNode
) -> NativeNode:
    Recipe = ResolveField(Graph, Descriptor, "rRecipe", "EntityRecipe")
    PointValue = Graph.ResolveId(Recipe.Fields["m_entityId"])
    if PointValue.ClassName != "WorkPoint":
        raise ValueError("Native Scale center is not a typed component origin point")
    RequireFields(
        PointValue,
        {
            "isOrigin": True,
            "originName": "O",
            "actIdentifier": "",
            "groupParent": None,
            "id": -1,
            "rDcNode": None,
            "rOwningDeriveFeature": None,
            "selectable": True,
            "rClientObject": None,
        },
    )
    EmptyFields(PointValue, ("DAGNodeParents", "children"))
    Origin = ResolveField(Graph, PointValue, "rParent", "OriginWorkGeometry")
    RequireFields(
        Origin, {"rParent": LocalRef(Context.Component.ObjectId), "rClientObject": None}
    )
    Members = LinkedNodes(Graph, Origin, "children")
    if (
        len(Members) != 7
        or len({Value.Identity for Value in Members}) != 7
        or PointValue not in Members
        or any(
            Value.Fields["isOrigin"] is not True
            or Value.Fields["rParent"] != LocalRef(Origin.ObjectId)
            for Value in Members
        )
    ):
        raise ValueError(
            "Native Scale origin membership is incomplete or contradictory"
        )
    if PointCoords(PointValue.Fields["point"]) != (0.0, 0.0, 0.0):
        raise ValueError(
            "Native Scale selected component origin has nonzero coordinates"
        )
    return PointValue
