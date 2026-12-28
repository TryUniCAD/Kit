from convert.adapters.Fusion.Native.Graph.ExtrudeContext import ExtrudeContext
from convert.adapters.Fusion.Native.Graph.GraphChecks import (
    LinkedNodes,
    RequireFields,
    ResolveField,
    SameNodes,
)
from convert.adapters.Fusion.Native.Graph.NativeGraph import NativeGraph
from convert.adapters.Fusion.Native.Graph.NativeNode import NativeNode
from convert.adapters.Fusion.Native.Rectangle.ReadRectEdges import ReadRectEdges


# source and offset nodes must exhaust the actual reciprocal dependency maps with no hidden active modeling predecessor
def CheckOffsetDeps(
    Graph: NativeGraph,
    Context: ExtrudeContext,
    OffsetValue: NativeNode,
    Distance: NativeNode,
    Target: NativeNode,
    Backend: NativeNode,
    SketchBindings: tuple[NativeNode, ...],
) -> None:
    Place = ResolveField(Graph, Context.SketchFeature, "rSketchPlaneMatrix", "DRMatrix")
    (Plane,) = LinkedNodes(Graph, Place, "dataRefs")
    (Profile,) = LinkedNodes(Graph, Context.Extrude, "profileDataRefs")
    (Region,) = LinkedNodes(Graph, Profile, "dataRefs")
    ToolValue = ResolveField(
        Graph, Context.Extrude, "rExtrudeToolBody", "DcExtrudeToolBody"
    )
    Component = Graph.OneClass("DcComponent")
    Order = (
        Component,
        Plane,
        Place,
        *SketchBindings,
        Context.SketchFeature,
        Region,
        Profile,
        Context.Along,
        Context.Taper,
        ToolValue,
        Context.Extrude,
        Backend,
        Target,
        Distance,
        OffsetValue,
    )
    Edges = {
        (Component.ObjectId, Value.ObjectId, 4096)
        for Value in (Context.SketchFeature, Context.Extrude, OffsetValue)
    }
    Edges.update(
        (First.ObjectId, Second.ObjectId, 1)
        for First, Second in (
            (Plane, Place),
            (Place, Context.SketchFeature),
            *((Value, Context.SketchFeature) for Value in SketchBindings),
            (Region, Profile),
            (Profile, ToolValue),
            (Context.Along, ToolValue),
            (Context.Taper, ToolValue),
            (ToolValue, Context.Extrude),
            (Context.Extrude, Backend),
            (Backend, Target),
            (Target, OffsetValue),
            (Distance, OffsetValue),
        )
    )
    Edges.update(
        (
            (Context.SketchFeature.ObjectId, Region.ObjectId, 4),
            (Context.Extrude.ObjectId, OffsetValue.ObjectId, 1024),
        )
    )
    SameNodes(
        LinkedNodes(Graph, Context.SketchFeature, "childNodes"),
        (Plane, Place, *SketchBindings),
    )
    SameNodes(
        LinkedNodes(Graph, Context.Extrude, "childNodes"),
        (Region, Profile, Context.Along, Context.Taper, ToolValue),
    )
    SameNodes(
        LinkedNodes(Graph, OffsetValue, "childNodes"),
        (Target, Backend, Distance),
    )
    SameNodes(Graph.ByClass("ModelDataRef"), (Profile, Target))
    SameNodes(Graph.ByClass("EntityDataRef"), (Plane,))
    SameNodes(Graph.ByClass("SketchRegionRef"), (Region,))
    Compute = ResolveField(
        Graph, Context.Fragment, "rComputeManager", "DcComputeManager"
    )
    Dependency = ResolveField(
        Graph, Context.Fragment, "rDependencyManager", "DcDependencyManager"
    )
    RequireFields(Compute, {"sortIsCurrent": True})
    RequireFields(Dependency, {"mapsAreCurrent": True})
    if (
        LinkedNodes(Graph, Compute, "sortedNodesAll") != Order
        or ReadRectEdges(Graph, Dependency.Fields["successorMap"]) != Edges
        or ReadRectEdges(Graph, Dependency.Fields["predecessorMap"])
        != {(Second, First, KindValue) for First, Second, KindValue in Edges}
    ):
        raise ValueError(
            "Native Offset compute order or reciprocal dependency graph is incomplete"
        )
