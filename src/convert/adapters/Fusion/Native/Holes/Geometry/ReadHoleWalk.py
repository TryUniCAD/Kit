from convert.Formats.Fusion.BrepCodec.Journal.Geometry.CoedgeNode import CoedgeNode
from convert.Formats.Fusion.BrepCodec.Journal.Geometry.FaceNode import FaceNode
from convert.Formats.Fusion.BrepCodec.Journal.Geometry.LoopNode import LoopNode
from convert.Formats.Fusion.BrepCodec.Journal.Planar.LiveTable import LiveTable
from convert.Formats.Fusion.BrepCodec.Journal.Planar.RequireLive import RequireLive
from convert.Formats.Fusion.BrepCodec.Journal.Planar.StableRef import StableRef


# complete face chains must terminate without cyclic or contradictory shell ownership
def ReadHoleFaces(Table: LiveTable, FirstRef: int, ShellRef: int) -> tuple[int, ...]:
    Result: list[int] = []
    Current = FirstRef
    Visited: set[int] = set()
    while Current != -1:
        Current = StableRef(Table, Current)
        if Current in Visited or len(Visited) >= 8:
            raise ValueError("Hole face chain is cyclic or exceeds its bounded domain")
        Visited.add(Current)
        Value = RequireLive(Table, Current, FaceNode)
        if StableRef(Table, Value.OwnerShell) != ShellRef or Value.DoubleSided:
            raise ValueError("Hole face has another shell or is double sided")
        Result.append(Current)
        Current = Value.NextFace
    if not Result:
        raise ValueError("Hole solid has no faces")
    return tuple(Result)


# every trimming loop must belong to exactly its declared bounded face
def ReadHoleLoops(Table: LiveTable, FaceRef: int) -> tuple[int, ...]:
    Result: list[int] = []
    Visited: set[int] = set()
    Current = RequireLive(Table, FaceRef, FaceNode).FirstLoop
    while Current != -1:
        Current = StableRef(Table, Current)
        if Current in Visited or len(Visited) >= 2:
            raise ValueError(
                "Hole trimming loop chain is cyclic or exceeds its bounded domain"
            )
        Visited.add(Current)
        Value = RequireLive(Table, Current, LoopNode)
        if StableRef(Table, Value.OwnerFace) != FaceRef:
            raise ValueError("Hole trimming loop belongs to another face")
        Result.append(Current)
        Current = Value.NextLoop
    if not Result:
        raise ValueError("Hole face has no trimming loops")
    return tuple(Result)


# reciprocal coedge rings preserve every directed boundary and reject hidden ownership breaks
def ReadHoleUses(Table: LiveTable, LoopRef: int) -> tuple[int, ...]:
    FirstRef = StableRef(Table, RequireLive(Table, LoopRef, LoopNode).FirstCoedge)
    Result: list[int] = []
    Current = FirstRef
    Visited: set[int] = set()
    while Current not in Visited:
        if len(Visited) >= 4:
            raise ValueError("Hole coedge ring exceeds its bounded domain")
        Visited.add(Current)
        Value = RequireLive(Table, Current, CoedgeNode)
        Following = RequireLive(Table, Value.NextCoedge, CoedgeNode)
        Prior = RequireLive(Table, Value.PriorCoedge, CoedgeNode)
        if (
            StableRef(Table, Value.OwnerLoop) != LoopRef
            or StableRef(Table, Following.PriorCoedge) != Current
            or StableRef(Table, Prior.NextCoedge) != Current
        ):
            raise ValueError("Hole coedge ring has contradictory ownership or links")
        if Value.Pcurve != -1:
            raise ValueError("Hole coedge carries an unqualified parameter curve")
        Result.append(Current)
        Current = StableRef(Table, Value.NextCoedge)
    if Current != FirstRef:
        raise ValueError("Hole coedge ring enters another cycle")
    return tuple(Result)
