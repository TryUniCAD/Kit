from convert.adapters.Fusion.Native.Graph.ExtrudeContext import ExtrudeContext
from convert.adapters.Fusion.Native.Graph.GraphChecks import (
    LinkedNodes,
    RequireFields,
    ResolveField,
    SameNodes,
)
from convert.adapters.Fusion.Native.Graph.GraphValues import CheckIdentity, ObjectFields
from convert.adapters.Fusion.Native.Graph.NativeGraph import NativeGraph
from convert.adapters.Fusion.Native.Graph.NativeNode import NativeNode


# every plane and point recipe must belong to its selected descriptor or reciprocal cache without orphan compatible semantic nodes
def CheckScalePlane(
    Graph: NativeGraph, Context: ExtrudeContext, ScaleValue: NativeNode
) -> None:
    Place = ResolveField(Graph, Context.SketchFeature, "rSketchPlaneMatrix", "DRMatrix")
    (PlaneRef,) = LinkedNodes(Graph, Place, "dataRefs")
    PlaneRecipe = ResolveField(Graph, PlaneRef, "rRecipe", "EntityRecipe")
    PlaneValue = Graph.ResolveId(PlaneRecipe.Fields["m_entityId"])
    if (
        PlaneValue.ClassName != "WorkPlane"
        or ObjectFields(PlaneValue.Fields["plane"])["normalReversed"] is not False
    ):
        raise ValueError("Native Scale source plane is not an unreversed work plane")
    (PlaneCache,) = LinkedNodes(Graph, PlaneRef, "caches")
    SameNodes((PlaneCache,), Graph.ByClass("ETCachedPlane"))
    if PlaneCache.Fields["rCachedGeometry"] != PlaneValue.Fields["plane"]:
        raise ValueError(
            "Native Scale source plane cache differs from its selected plane"
        )
    CheckIdentity(PlaneCache.Fields["sketchTransf"])
    PlaneOwner = ResolveField(Graph, PlaneCache, "progenitor", "EntityProgenitor")
    RequireFields(PlaneOwner, {"rParent": None})
    CachedPlane = ResolveField(Graph, PlaneOwner, "m_entityRecipe", "EntityRecipe")
    RequireFields(CachedPlane, {"m_entityId": PlaneValue.ObjectId})
    Center = ResolveField(Graph, ScaleValue, "refPoint", "DRPoint")
    (PointRef,) = LinkedNodes(Graph, Center, "dataRefs")
    PointRecipe = ResolveField(Graph, PointRef, "rRecipe", "EntityRecipe")
    (PointCache,) = LinkedNodes(Graph, PointRef, "caches")
    PointOwner = ResolveField(Graph, PointCache, "progenitor", "EntityProgenitor")
    CachedPoint = ResolveField(Graph, PointOwner, "m_entityRecipe", "EntityRecipe")
    SameNodes(
        (PlaneRecipe, CachedPlane, PointRecipe, CachedPoint),
        Graph.ByClass("EntityRecipe"),
    )
    SameNodes((PlaneOwner, PointOwner), Graph.ByClass("EntityProgenitor"))
