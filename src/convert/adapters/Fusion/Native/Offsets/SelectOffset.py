from convert.adapters.Fusion.Native.Graph.ExtrudeContext import ExtrudeContext
from convert.adapters.Fusion.Native.Graph.GraphChecks import (
    LinkedNodes,
    ResolveField,
    SameNodes,
)
from convert.adapters.Fusion.Native.Graph.NativeGraph import NativeGraph
from convert.adapters.Fusion.Native.Graph.NativeNode import NativeNode
from convert.adapters.Fusion.Native.Graph.OrderedFeatures import OrderedFeatures


# offset operands require their complete owned predecessor history before source geometry can supply editable selections
def SelectOffset(Graph: NativeGraph) -> tuple[ExtrudeContext, NativeNode]:
    Component = Graph.OneClass("FusionComponent")
    Fragment, Features = OrderedFeatures(Graph, Component)
    if tuple(Value.ClassName for Value in Features) != (
        "DcSketch",
        "DcExtrudeFeature",
        "DcOffsetFacesFeature",
    ):
        raise ValueError(
            "Native Offset requires exactly sketch extrusion offset history"
        )
    SameNodes(
        Features,
        tuple(
            Value
            for Value in Graph.Nodes.values()
            if Value.SegmentId == 0 and Graph.HasBase(Value, "DcFeature")
        ),
    )
    SketchFeature, Extrude, OffsetValue = Features
    Sketch = ResolveField(Graph, SketchFeature, "rSketch", "MSketch")
    Plane = ResolveField(Graph, Sketch, "UCS", "CoordinateSystem")
    Along = ResolveField(Graph, Extrude, "rAlongDistance", "DcDoubleParameter")
    Taper = ResolveField(Graph, Extrude, "rTaperAngle", "DcDoubleParameter")
    Bodies = LinkedNodes(Graph, Extrude, "dcBodies")
    if len(Bodies) != 1 or Bodies[0].ClassName != "DcBody":
        raise ValueError("Native Offset source extrusion requires exactly one body")
    BodyNode = ResolveField(Graph, Bodies[0], "rBody", "Body")
    return (
        ExtrudeContext(
            Component,
            Fragment,
            SketchFeature,
            Sketch,
            Plane,
            Extrude,
            Along,
            Taper,
            BodyNode,
            Bodies[0],
        ),
        OffsetValue,
    )
