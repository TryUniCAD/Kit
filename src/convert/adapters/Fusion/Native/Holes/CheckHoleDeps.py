from convert.adapters.Fusion.Native.Graph.GraphChecks import (
    LinkedNodes,
    RequireFields,
    ResolveField,
    SameNodes,
)
from convert.adapters.Fusion.Native.Graph.NativeGraph import NativeGraph
from convert.adapters.Fusion.Native.Holes.HoleGraphProof import HoleGraphProof
from convert.adapters.Fusion.Native.Rectangle.ReadRectEdges import ReadRectEdges
from convert.adapters.Fusion.Native.Rectangle.RectSketchProof import RectSketchProof


# actual compute order must exhaust the source sketch stock and hole operands without hidden modeling predecessors
def CheckHoleDeps(
    Graph: NativeGraph, Proof: HoleGraphProof, Rectangle: RectSketchProof
) -> None:
    Source = Proof.Source
    Context = Source.Context
    Place = ResolveField(Graph, Context.SketchFeature, "rSketchPlaneMatrix", "DRMatrix")
    (Plane,) = LinkedNodes(Graph, Place, "dataRefs")
    (Profile,) = LinkedNodes(Graph, Context.Extrude, "profileDataRefs")
    (Region,) = LinkedNodes(Graph, Profile, "dataRefs")
    ToolValue = ResolveField(
        Graph, Context.Extrude, "rExtrudeToolBody", "DcExtrudeToolBody"
    )
    HoleTool = ResolveField(Graph, Source.Feature, "rHoleToolBody", "DcHoleToolBody")
    Bindings = tuple(
        ResolveField(Graph, Source.Feature, FieldName, "DcDoubleParameter")
        for FieldName in ("rHoleDepth", "rHoleDiameter", "rTipAngle")
    )
    Component = Graph.OneClass("DcComponent")
    Order = (
        Component,
        Plane,
        Place,
        *Rectangle.Bindings,
        Context.SketchFeature,
        Region,
        Profile,
        Context.Along,
        Context.Taper,
        ToolValue,
        Context.Extrude,
        Source.Backend,
        Source.Target,
        Source.PointRef,
        Source.Origin,
        Source.AxisRef,
        Source.AxisValue,
        *Bindings,
        HoleTool,
        Source.Feature,
    )
    Edges = {
        (Component.ObjectId, Value.ObjectId, 4096)
        for Value in (Context.SketchFeature, Context.Extrude, Source.Feature)
    }
    Edges.update(
        (First.ObjectId, Second.ObjectId, 1)
        for First, Second in (
            (Plane, Place),
            (Place, Context.SketchFeature),
            *((Value, Context.SketchFeature) for Value in Rectangle.Bindings),
            (Region, Profile),
            (Profile, ToolValue),
            (Context.Along, ToolValue),
            (Context.Taper, ToolValue),
            (ToolValue, Context.Extrude),
            (Context.Extrude, Source.Backend),
            (Source.Backend, Source.Target),
            (Source.Target, Source.Feature),
            (Source.PointRef, Source.Origin),
            (Source.AxisRef, Source.AxisValue),
            (Source.Origin, HoleTool),
            (Source.AxisValue, HoleTool),
            *((Value, HoleTool) for Value in Bindings),
            (HoleTool, Source.Feature),
        )
    )
    Edges.update(
        (
            (Context.SketchFeature.ObjectId, Region.ObjectId, 4),
            (Context.Extrude.ObjectId, Source.Feature.ObjectId, 1024),
            (Context.Extrude.ObjectId, Source.PointRef.ObjectId, 4),
            (Context.Extrude.ObjectId, Source.AxisRef.ObjectId, 4),
        )
    )
    SameNodes(
        LinkedNodes(Graph, Context.SketchFeature, "childNodes"),
        (Plane, Place, *Rectangle.Bindings),
    )
    SameNodes(
        LinkedNodes(Graph, Context.Extrude, "childNodes"),
        (Region, Profile, Context.Along, Context.Taper, ToolValue),
    )
    SameNodes(Graph.ByClass("ModelDataRef"), (Profile, Source.Target))
    SameNodes(Graph.ByClass("EntityDataRef"), (Plane,))
    SameNodes(Graph.ByClass("SketchRegionRef"), (Region,))
    SameNodes(Graph.ByClass("BrepRef"), (Source.PointRef, Source.AxisRef))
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
            "Native Hole compute order or reciprocal dependency graph is incomplete"
        )
