from convert.adapters.solidworks.Archive.Construction.Capsules.Sketch.CapsuleGraph import (
    CapsuleGraph,
)
from convert.adapters.solidworks.Archive.Construction.Circles.MakeArcHandle import (
    MakeArcHandle,
)
from convert.adapters.solidworks.Archive.Construction.Sketch.MakeLineHandle import (
    MakeLineHandle,
)
from convert.adapters.solidworks.Archive.Objects.ArchiveNode import ArchiveNode
from convert.adapters.solidworks.Assembly.PlanarMates.GraphValue import FieldInt


# each shared endpoint must retain an independent handle for the incoming and outgoing segments
def BindCapEndsMut(
    Graph: CapsuleGraph, Segment: ArchiveNode, Index: int
) -> tuple[ArchiveNode, ...]:
    Fields = Segment.FieldsValue
    IsCurve = Segment in Graph.ArcValues
    Target = "_arc" if IsCurve else "_line"
    MakeHandle = MakeArcHandle if IsCurve else MakeLineHandle
    Endpoints = tuple(
        ArchiveNode.RequireNode(Fields[RoleName]) for RoleName in ("_start", "_end")
    )
    for Point in Endpoints:
        Values = Point.FieldsValue
        SlotName = "h1" if Values["h1"] is None else "h2"
        if Values[SlotName] is not None:
            raise ValueError("capsule endpoint has too many incident segments")
        Values[SlotName] = MakeHandle(Graph.SketchValue, Segment, Index)
    Fields["fd0"] = int(
        (IsCurve or not (FieldInt(Fields, "f54") & 8))
        and all(
            any(
                isinstance(Handle, ArchiveNode)
                and Handle.FieldsValue.get(Target) is Segment
                for Handle in (Point.FieldsValue["h1"], Point.FieldsValue["h2"])
            )
            for Point in Endpoints
        )
    )
    return Endpoints
