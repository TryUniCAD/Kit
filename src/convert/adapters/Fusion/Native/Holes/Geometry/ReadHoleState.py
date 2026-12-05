from convert.adapters.Fusion.Native.Holes.Geometry.CheckHolePlace import CheckHolePlace
from convert.adapters.Fusion.Native.Holes.Geometry.HoleBodyState import HoleBodyState
from convert.adapters.Fusion.Native.Holes.Geometry.ReadHoleWalk import (
    ReadHoleFaces,
    ReadHoleLoops,
    ReadHoleUses,
)
from convert.adapters.Fusion.Native.Holes.Geometry.CheckHoleLinks import CheckHoleLinks
from convert.Formats.Fusion.BrepCodec.Journal.Geometry.BodyNode import BodyNode
from convert.Formats.Fusion.BrepCodec.Journal.Geometry.CoedgeNode import CoedgeNode
from convert.Formats.Fusion.BrepCodec.Journal.Geometry.EdgeNode import EdgeNode
from convert.Formats.Fusion.BrepCodec.Journal.Geometry.LumpNode import LumpNode
from convert.Formats.Fusion.BrepCodec.Journal.Geometry.ShellNode import ShellNode
from convert.Formats.Fusion.BrepCodec.Journal.Planar.LiveTable import LiveTable
from convert.Formats.Fusion.BrepCodec.Journal.Planar.RequireLive import RequireLive
from convert.Formats.Fusion.BrepCodec.Journal.Planar.StableRef import StableRef


# the final body must close one physical lump shell and every actual boundary incidence
def ReadHoleState(Table: LiveTable, BodyRef: int) -> HoleBodyState:
    BodyValue = RequireLive(Table, BodyRef, BodyNode)
    LumpRef = StableRef(Table, BodyValue.FirstLump)
    LumpValue = RequireLive(Table, LumpRef, LumpNode)
    ShellRef = StableRef(Table, LumpValue.FirstShell)
    ShellValue = RequireLive(Table, ShellRef, ShellNode)
    CheckHolePlace(Table, BodyValue.TransformRef)
    if (
        LumpValue.NextLump != -1
        or ShellValue.FirstWire != -1
        or ShellValue.NextShell != -1
        or StableRef(Table, LumpValue.OwnerBody) != BodyRef
        or StableRef(Table, ShellValue.OwnerLump) != LumpRef
    ):
        raise ValueError("Hole body placement or lump shell ownership differs")
    Faces = ReadHoleFaces(Table, ShellValue.FirstFace, ShellRef)
    Loops = tuple(
        LoopRef for FaceRef in Faces for LoopRef in ReadHoleLoops(Table, FaceRef)
    )
    UseValues = tuple(
        UseRef for LoopRef in Loops for UseRef in ReadHoleUses(Table, LoopRef)
    )
    Edges = tuple(
        sorted(
            {
                StableRef(Table, RequireLive(Table, UseRef, CoedgeNode).EdgeRef)
                for UseRef in UseValues
            }
        )
    )
    Vertices = tuple(
        sorted(
            {
                StableRef(Table, VertexRef)
                for EdgeRef in Edges
                for VertexRef in (
                    RequireLive(Table, EdgeRef, EdgeNode).StartVertex,
                    RequireLive(Table, EdgeRef, EdgeNode).EndVertex,
                )
            }
        )
    )
    State = HoleBodyState(Table, BodyRef, Faces, Loops, UseValues, Edges, Vertices)
    CheckHoleLinks(State)
    return State
