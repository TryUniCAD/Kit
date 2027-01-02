from convert.adapters.Fusion.Native.Graph.GraphChecks import (
    LinkedNodes,
    RequireFields,
    ResolveField,
    SameNodes,
    EmptyFields,
)
from convert.adapters.Fusion.Native.Graph.GraphValues import PointCoords, ObjectFields
from convert.adapters.Fusion.Native.Graph.NativeGraph import NativeGraph
from convert.adapters.Fusion.Native.Graph.ExtrudeContext import ExtrudeContext
from convert.adapters.Fusion.Native.Graph.NativeNode import NativeNode
from convert.adapters.Fusion.Native.Moves.CheckMoveGraph import ReadMoveRecipe
from convert.Formats.Fusion.SegmentCodec.Features.Model.LocalRef import LocalRef


# exact whole body ownership distinguishes the live seed from an unrelated geometrically equal solid
def ReadMirrBody(
    Graph: NativeGraph,
    Context: ExtrudeContext,
    Feature: NativeNode,
    Pattern: NativeNode,
) -> tuple[NativeNode, NativeNode, str]:
    Target = ResolveField(Graph, Pattern, "rSourceRef", "ModelDataRef")
    (Backend,) = LinkedNodes(Graph, Target, "dataRefs")
    if Backend.ClassName != "DRBody":
        raise ValueError("Mirror source must select one whole body")
    SameNodes((Backend,), Graph.ByClass("DRBody"))
    RequireFields(
        Target,
        {
            "rParentFeature": LocalRef(Feature.ObjectId),
            "rOwnerOccurrence": None,
            "rTargetOccurrence": None,
            "trackingType": 8,
            "updateFlag": 0,
            "xRefAssetHash": 0,
        },
    )
    RequireFields(
        Backend,
        {
            "rParentFeature": LocalRef(Feature.ObjectId),
            "trackingType": 8,
            "updateFlag": 0,
            "xRefAssetHash": 0,
        },
    )
    EmptyFields(Backend, ("caches",))
    SameNodes(LinkedNodes(Graph, Backend, "refBodies"), (Context.DcBody,))
    RequireFields(
        Context.DcBody,
        {
            "rOwnFeature": LocalRef(Context.Extrude.ObjectId),
            "bodyUuid": Context.BodyNode.Fields["persistentId"],
            "isEliminated": False,
            "isVisibleBeforeRollback": True,
        },
    )
    return Target, Backend, ReadMoveRecipe(Graph, Context, Backend)


# the defining plane must resolve by identity to the local component yz origin datum
def ReadMirrPlane(
    Graph: NativeGraph, Feature: NativeNode, Pattern: NativeNode
) -> tuple[NativeNode, NativeNode, NativeNode]:
    Target = ResolveField(Graph, Pattern, "rRefPlaneDataRef", "ModelDataRef")
    (Backend,) = LinkedNodes(Graph, Target, "dataRefs")
    if Backend.ClassName != "EntityDataRef":
        raise ValueError("Mirror defining plane backend is unsupported")
    Recipe = ResolveField(Graph, Backend, "rRecipe", "EntityRecipe")
    Plane = Graph.ResolveId(Recipe.Fields["m_entityId"])
    if Plane.ClassName != "WorkPlane":
        raise ValueError("Mirror defining reference is not a work plane")
    RequireFields(
        Plane,
        {"isOrigin": True, "originName": "YZ", "rDcNode": None, "eCreationType": 0},
    )
    Fields = ObjectFields(Plane.Fields["plane"])
    if (
        Fields["normalReversed"] is not False
        or PointCoords(Fields["origin"]) != (0.0, 0.0, 0.0)
        or PointCoords(Fields["uAxis"]) != (0.0, 1.0, 0.0)
        or PointCoords(Fields["vAxis"]) != (0.0, 0.0, 1.0)
    ):
        raise ValueError(
            "Mirror defining plane does not describe component yz reflection"
        )
    for NodeValue in (Target, Backend):
        RequireFields(
            NodeValue,
            {
                "rParentFeature": LocalRef(Feature.ObjectId),
                "trackingType": 5,
                "updateFlag": 0,
                "xRefAssetHash": 0,
            },
        )
        EmptyFields(NodeValue, ("refBodies",))
    RequireFields(Target, {"rOwnerOccurrence": None, "rTargetOccurrence": None})
    return Target, Backend, Plane
