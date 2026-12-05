from convert.adapters.Fusion.Native.Graph.ExtrudeContext import ExtrudeContext
from convert.adapters.Fusion.Native.Graph.GraphChecks import (
    EmptyFields,
    LinkedNodes,
    RequireFields,
    ResolveField,
    SameNodes,
)
from convert.adapters.Fusion.Native.Graph.GraphValues import (
    CheckIdentity,
    ObjectFields,
    PointCoords,
)
from convert.adapters.Fusion.Native.Graph.NativeGraph import NativeGraph
from convert.adapters.Fusion.Native.Graph.NativeNode import NativeNode
from convert.adapters.Fusion.Native.Scales.ReadScaleOrigin import ReadScaleOrigin
from interchange.geometry.Models.Selection import Selection
from interchange.geometry.Models.VectorSpace import SpaceVector


# origin centers need reciprocal component point recipes and independently matching descriptor caches before exposing a selectable point
def ReadScaleCenter(
    Graph: NativeGraph, Context: ExtrudeContext, ScaleValue: NativeNode
) -> tuple[NativeNode, NativeNode, Selection]:
    Center = ResolveField(Graph, ScaleValue, "refPoint", "DRPoint")
    SameNodes((Center,), Graph.ByClass("DRPoint"))
    RequireFields(
        Center,
        {
            "refType": 9,
            "pickPtParam": None,
            "boundingboxIndex": 0,
            "rOwnerOccurrence": None,
            "rTargetOccurrence": None,
            "trackingType": 4,
            "updateFlag": 0,
            "xRefAssetHash": 0,
        },
    )
    if ObjectFields(Center.Fields["param"]) != {"x": 0.0, "y": 0.0} or ObjectFields(
        Center.Fields["tangentPointData"]
    ) != {
        "tangentPointParam0": -1.0,
        "tangentPointParam1": -1.0,
        "tangentPointParam2": -1.0,
    }:
        raise ValueError(
            "Native Scale center retains unsupported point or tangent controls"
        )
    EmptyFields(Center, ("refBodies",))
    Descriptors = LinkedNodes(Graph, Center, "dataRefs")
    if len(Descriptors) != 1 or Descriptors[0].ClassName != "EntityDataRef":
        raise ValueError("Native Scale origin center requires one entity descriptor")
    Descriptor = Descriptors[0]
    RequireFields(Descriptor, {"trackingType": 33, "updateFlag": 0, "xRefAssetHash": 0})
    EmptyFields(Descriptor, ("refBodies",))
    PointValue = ReadScaleOrigin(Graph, Context, Descriptor)
    Point = PointCoords(PointValue.Fields["point"])
    if PointCoords(Center.Fields["point3d"]) != Point:
        raise ValueError("Native Scale center disagrees with its component origin")
    PointCaches = LinkedNodes(Graph, Descriptor, "caches")
    if (
        len(PointCaches) != 1
        or PointCaches[0].ClassName != "ETCachedPoint3d"
        or PointCoords(PointCaches[0].Fields["rCachedGeometry"]) != Point
    ):
        raise ValueError(
            "Native Scale origin descriptor cache differs from its selected point"
        )
    SameNodes(PointCaches, Graph.ByClass("ETCachedPoint3d"))
    CheckIdentity(PointCaches[0].Fields["sketchTransf"])
    Progenitor = ResolveField(Graph, PointCaches[0], "progenitor", "EntityProgenitor")
    RequireFields(Progenitor, {"rParent": None})
    ProvenRecipe = ResolveField(Graph, Progenitor, "m_entityRecipe", "EntityRecipe")
    RequireFields(ProvenRecipe, {"m_entityId": PointValue.ObjectId})
    Caches = LinkedNodes(Graph, Center, "caches")
    if len(Caches) != 1 or Caches[0].ClassName != "ETCachedMatrix3d":
        raise ValueError("Native Scale center requires one identity matrix cache")
    return (
        Center,
        Descriptor,
        Selection(
            f"{ScaleValue.Identity}:center",
            "Scale center",
            (),
            query={
                "kind": "component_origin_point",
                "native_component_id": Context.Component.ObjectId,
                "native_point_id": PointValue.ObjectId,
            },
            point=SpaceVector(*Point),
        ),
    )
