from convert.adapters.Fusion.Native.Cuts.ReadCacheFaces import ReadCacheFaces
from convert.Formats.Fusion.BrepCodec.Journal.Attributes.SketchAttrib import (
    SketchAttrib,
)
from convert.Formats.Fusion.BrepCodec.Journal.Attributes.TagAttrib import TagAttrib
from convert.Formats.Fusion.BrepCodec.Journal.Geometry.BodyNode import BodyNode
from convert.Formats.Fusion.BrepCodec.Journal.Geometry.EdgeNode import EdgeNode
from convert.Formats.Fusion.BrepCodec.Journal.Geometry.FaceNode import FaceNode
from convert.Formats.Fusion.BrepCodec.Journal.Geometry.LumpNode import LumpNode
from convert.Formats.Fusion.BrepCodec.Journal.Geometry.VertexNode import VertexNode
from convert.Formats.Fusion.BrepCodec.Journal.Planar.LiveTable import LiveTable
from convert.Formats.Fusion.BrepCodec.Journal.Planar.RequireLive import RequireLive


# each cache role must own all its topology geometry and reciprocal attributes without borrowing records from another role
def OffsetSnapSlots(Table: LiveTable, BodySlot: int) -> set[int]:
    BodyValue = RequireLive(Table, BodySlot, BodyNode)
    LumpValue = RequireLive(Table, BodyValue.FirstLump, LumpNode)
    Faces = ReadCacheFaces(Table, BodySlot)
    Edges = {
        UseValue.EdgeRef for FaceValue in Faces for UseValue in FaceValue.BoundaryUses
    }
    Vertices = {
        UseValue.StartVertex
        for FaceValue in Faces
        for UseValue in FaceValue.BoundaryUses
    }
    Slots = {
        BodySlot,
        BodyValue.FirstLump,
        LumpValue.FirstShell,
        *(FaceValue.FaceRef for FaceValue in Faces),
        *Edges,
        *Vertices,
        *(
            RequireLive(Table, FaceValue.FaceRef, FaceNode).FirstLoop
            for FaceValue in Faces
        ),
        *(
            RequireLive(Table, FaceValue.FaceRef, FaceNode).Surface
            for FaceValue in Faces
        ),
        *(
            UseValue.CoedgeRef
            for FaceValue in Faces
            for UseValue in FaceValue.BoundaryUses
        ),
        *(RequireLive(Table, EdgeValue, EdgeNode).CurveRef for EdgeValue in Edges),
        *(RequireLive(Table, Vertex, VertexNode).PointRef for Vertex in Vertices),
    }
    for SlotValue in tuple(Slots):
        NodeValue = Table.Entities[SlotValue]
        Prefix = getattr(NodeValue, "Prefix", None)
        if Prefix is None or Prefix.EntityTag != -1:
            raise ValueError(
                "Offset snapshot contains an unsupported physical identity"
            )
        Slots.update(OffsetSnapTags(Table, SlotValue, Prefix.Attribute))
    return Slots


# snapshot attributes must be complete reciprocal chains on the exact topology that designated them
def OffsetSnapTags(Table: LiveTable, Owner: int, Current: int) -> set[int]:
    SeenSlots: set[int] = set()
    Prior = -1
    while Current != -1:
        if Current in SeenSlots or Current < 0 or Current >= len(Table.Entities):
            raise ValueError("Offset snapshot attribute chain is cyclic or unresolved")
        Value = Table.Entities[Current]
        if (
            not isinstance(Value, (TagAttrib, SketchAttrib))
            or Value.Links.OwnerRef != Owner
            or Value.Links.PriorAttrib != Prior
        ):
            raise ValueError("Offset snapshot attribute chain has another owner")
        if isinstance(Value, TagAttrib) and (
            Value.Attribute != -1 or len(Value.Groups) != 1
        ):
            raise ValueError(
                "Offset snapshot naming attribute has unsupported nested data"
            )
        SeenSlots.add(Current)
        Prior, Current = Current, Value.Links.NextAttrib
    return SeenSlots
