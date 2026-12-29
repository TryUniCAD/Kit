from convert.adapters.Fusion.Native.Holes.Geometry.HoleBodyState import HoleBodyState
from convert.adapters.Fusion.Native.Holes.Geometry.ReadHoleWalk import ReadHoleUses
from convert.Formats.Fusion.BrepCodec.Journal.Geometry.CoedgeNode import CoedgeNode
from convert.Formats.Fusion.BrepCodec.Journal.Geometry.EdgeNode import EdgeNode
from convert.Formats.Fusion.BrepCodec.Journal.Planar.ReadVertexPoint import (
    ReadVertexPoint,
)
from convert.Formats.Fusion.BrepCodec.Journal.Planar.RequireLive import RequireLive
from convert.Formats.Fusion.BrepCodec.Journal.Planar.StableRef import StableRef


# solid partners and vertex owners must provide a closed reciprocal manifold rather than matching counts alone
def CheckHoleLinks(State: HoleBodyState) -> None:
    Table = State.Table
    if len(set(State.LoopRefs)) != len(State.LoopRefs) or len(
        set(State.UseRefs)
    ) != len(State.UseRefs):
        raise ValueError("Hole loops or coedges have multiple owners")
    for EdgeRef in State.EdgeRefs:
        EdgeValue = RequireLive(Table, EdgeRef, EdgeNode)
        UseValues = tuple(
            UseRef
            for UseRef in State.UseRefs
            if StableRef(Table, RequireLive(Table, UseRef, CoedgeNode).EdgeRef)
            == EdgeRef
        )
        if (
            len(UseValues) != 2
            or StableRef(Table, EdgeValue.OwnerCoedge) not in UseValues
        ):
            raise ValueError("Hole edge does not have exactly two owned coedges")
        First, Second = (RequireLive(Table, UseRef, CoedgeNode) for UseRef in UseValues)
        if (
            StableRef(Table, First.Partner) != UseValues[1]
            or StableRef(Table, Second.Partner) != UseValues[0]
            or First.Reversed == Second.Reversed
        ):
            raise ValueError("Hole partner coedges do not oppose each other")
    for VertexRef in State.VertexRefs:
        _ = ReadVertexPoint(Table, VertexRef)
    for LoopRef in State.LoopRefs:
        UseNodes = tuple(
            RequireLive(Table, UseRef, CoedgeNode)
            for UseRef in ReadHoleUses(Table, LoopRef)
        )
        Edges = tuple(RequireLive(Table, Value.EdgeRef, EdgeNode) for Value in UseNodes)
        EndPairs = tuple(
            (
                StableRef(
                    Table,
                    EdgeValue.EndVertex if UseValue.Reversed else EdgeValue.StartVertex,
                ),
                StableRef(
                    Table,
                    EdgeValue.StartVertex if UseValue.Reversed else EdgeValue.EndVertex,
                ),
            )
            for UseValue, EdgeValue in zip(UseNodes, Edges, strict=True)
        )
        if any(
            EndPairs[Index][1] != EndPairs[(Index + 1) % len(EndPairs)][0]
            for Index in range(len(EndPairs))
        ):
            raise ValueError(
                "Hole trimming loop does not close through shared vertices"
            )
    if (
        len(State.VertexRefs)
        - len(State.EdgeRefs)
        + 2 * len(State.FaceRefs)
        - len(State.LoopRefs)
        != 2
    ):
        raise ValueError(
            "Hole body does not have the bounded solid Euler characteristic"
        )
