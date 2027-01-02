from convert.Formats.Fusion.BrepCodec.Journal.Geometry.BodyNode import BodyNode
from convert.Formats.Fusion.BrepCodec.Journal.Geometry.LumpNode import LumpNode
from convert.Formats.Fusion.BrepCodec.Journal.Geometry.ShellNode import ShellNode
from convert.Formats.Fusion.BrepCodec.Journal.Geometry.FaceNode import FaceNode
from convert.Formats.Fusion.BrepCodec.Journal.Geometry.LoopNode import LoopNode
from convert.Formats.Fusion.BrepCodec.Journal.Geometry.CoedgeNode import CoedgeNode
from convert.Formats.Fusion.BrepCodec.Journal.Geometry.EdgeNode import EdgeNode
from convert.Formats.Fusion.BrepCodec.Journal.Geometry.VertexNode import VertexNode
from convert.Formats.Fusion.BrepCodec.Journal.Geometry.PointNode import PointNode
from convert.Formats.Fusion.BrepCodec.Journal.Geometry.PlaneNode import PlaneNode
from convert.Formats.Fusion.BrepCodec.Journal.Geometry.StraightNode import StraightNode
from convert.Formats.Fusion.BrepCodec.Journal.Planar.LiveTable import LiveTable
from convert.Formats.Fusion.BrepCodec.Journal.Attributes.SketchAttrib import (
    SketchAttrib,
)
from convert.Formats.Fusion.BrepCodec.Journal.Attributes.TagAttrib import TagAttrib
from convert.Formats.Fusion.BrepCodec.Journal.Attributes.TimeAttrib import TimeAttrib
from convert.Formats.Fusion.BrepCodec.Journal.Planar.StableRef import StableRef


# every attribute must belong reciprocally to one physical owner with a complete acyclic chain
def CheckMirrAttrs(Table: LiveTable) -> None:
    Attributes = {
        SlotRef
        for SlotRef in Table.LiveSlots
        if isinstance(Table.Entities[SlotRef], (SketchAttrib, TagAttrib, TimeAttrib))
    }
    Visited: set[int] = set()
    for SlotRef in Table.LiveSlots:
        Value = Table.Entities[SlotRef]
        if not isinstance(
            Value,
            (
                BodyNode,
                LumpNode,
                ShellNode,
                FaceNode,
                LoopNode,
                CoedgeNode,
                EdgeNode,
                VertexNode,
                PointNode,
                PlaneNode,
                StraightNode,
            ),
        ):
            continue
        Current = Value.Prefix.Attribute
        Prior = -1
        while Current != -1:
            Current = StableRef(Table, Current)
            if Current not in Attributes or Current in Visited:
                raise ValueError(
                    "Mirror attribute chains are cyclic shared or incorrectly typed"
                )
            Attrib = Table.Entities[Current]
            if not isinstance(Attrib, (SketchAttrib, TagAttrib, TimeAttrib)):
                raise ValueError("Mirror attribute chain has incompatible typed node")
            Links = Attrib.Links
            if (
                StableRef(Table, Links.OwnerRef) != SlotRef
                or (
                    Links.PriorAttrib != -1
                    and StableRef(Table, Links.PriorAttrib) != Prior
                )
                or (Links.PriorAttrib == -1 and Prior != -1)
            ):
                raise ValueError(
                    "Mirror attribute owner or previous link is not reciprocal"
                )
            if isinstance(Attrib, TagAttrib) and Attrib.Attribute != -1:
                raise ValueError("Mirror has unsupported nested tag attributes")
            Visited.add(Current)
            Prior, Current = Current, Links.NextAttrib
    if Attributes != Visited:
        raise ValueError("Mirror contains attributes outside reciprocal owner chains")
