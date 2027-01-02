from convert.adapters.Fusion.Native.Holes.Geometry.HoleBodyState import HoleBodyState
from convert.Formats.Fusion.BrepCodec.Journal.Geometry.BodyNode import BodyNode
from convert.Formats.Fusion.BrepCodec.Journal.Geometry.CoedgeNode import CoedgeNode
from convert.Formats.Fusion.BrepCodec.Journal.Geometry.EdgeNode import EdgeNode
from convert.Formats.Fusion.BrepCodec.Journal.Geometry.FaceNode import FaceNode
from convert.Formats.Fusion.BrepCodec.Journal.Geometry.LoopNode import LoopNode
from convert.Formats.Fusion.BrepCodec.Journal.Geometry.VertexNode import VertexNode
from convert.Formats.Fusion.BrepCodec.Journal.Geometry.WireNode import WireNode


# no extra current topology may hide outside the selected closed hole body
def CheckHoleCensus(State: HoleBodyState) -> None:
    Table = State.Table
    for ClassType, References in (
        (BodyNode, (State.BodyRef,)),
        (FaceNode, State.FaceRefs),
        (LoopNode, State.LoopRefs),
        (CoedgeNode, State.UseRefs),
        (EdgeNode, State.EdgeRefs),
        (VertexNode, State.VertexRefs),
    ):
        Actual = {
            Reference
            for Reference in Table.LiveSlots
            if isinstance(Table.Entities[Reference], ClassType)
        }
        if Actual != set(References):
            raise ValueError(
                "Hole current topology has records outside the selected body"
            )
    if any(
        isinstance(Table.Entities[Reference], WireNode) for Reference in Table.LiveSlots
    ):
        raise ValueError("Hole current geometry has unqualified standalone wires")
