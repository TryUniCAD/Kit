from dataclasses import replace as Replace

from convert.adapters.Fusion.Native.Holes.Geometry.HoleBodyState import HoleBodyState
from convert.adapters.Fusion.Native.Holes.Geometry.MapHoleCurve import MapHoleCurve
from convert.adapters.Fusion.Native.Holes.Geometry.MapHoleSurface import MapHoleSurface
from convert.adapters.Fusion.Native.Holes.Geometry.ReadHoleWalk import (
    ReadHoleLoops,
    ReadHoleUses,
)
from convert.Formats.Fusion.BrepCodec.Journal.Geometry.BodyNode import BodyNode
from convert.Formats.Fusion.BrepCodec.Journal.Geometry.CoedgeNode import CoedgeNode
from convert.Formats.Fusion.BrepCodec.Journal.Geometry.EdgeNode import EdgeNode
from convert.Formats.Fusion.BrepCodec.Journal.Geometry.FaceNode import FaceNode
from convert.Formats.Fusion.BrepCodec.Journal.Planar.ReadVertexPoint import (
    ReadVertexPoint,
)
from convert.Formats.Fusion.BrepCodec.Journal.Planar.RequireLive import RequireLive
from convert.Formats.Fusion.BrepCodec.Journal.Planar.StableRef import StableRef
from interchange.brep.Topology.BrepModel import BrepModel
from interchange.brep.Topology.BrepTopology import (
    BrepBody,
    BrepCoedge,
    BrepEdge,
    BrepFace,
    BrepFaceUse,
    BrepLoop,
    BrepRegion,
    BrepShell,
    BrepShellUse,
    BrepVertex,
)
from interchange.geometry.Models.VectorSpace import SpaceVector


# direct source identities keep every curve edge and vertex reference traceable through the neutral solid
def MapHoleEdges(State: HoleBodyState, BodyId: str) -> BrepModel:
    Table = State.Table
    Curves = tuple(
        MapHoleCurve(Table, EdgeRef, f"{BodyId}:curve:{EdgeRef}")
        for EdgeRef in State.EdgeRefs
    )
    Vertices = tuple(
        BrepVertex(
            f"{BodyId}:vertex:{VertexRef}",
            SpaceVector(*(Value * 10 for Value in ReadVertexPoint(Table, VertexRef))),
            attributes={"fusion.asm.slot": VertexRef},
        )
        for VertexRef in State.VertexRefs
    )
    Edges: list[BrepEdge] = []
    for EdgeRef, Curve in zip(State.EdgeRefs, Curves, strict=True):
        EdgeValue = RequireLive(Table, EdgeRef, EdgeNode)
        SignValue = -1 if EdgeValue.Reversed else 1
        Edges.append(
            BrepEdge(
                f"{BodyId}:edge:{EdgeRef}",
                f"{BodyId}:vertex:{StableRef(Table, EdgeValue.StartVertex)}",
                f"{BodyId}:vertex:{StableRef(Table, EdgeValue.EndVertex)}",
                Curve.id,
                SignValue * EdgeValue.StartParam,
                SignValue * EdgeValue.EndParam,
                attributes={
                    "fusion.asm.slot": EdgeRef,
                    "fusion.asm.convexity": EdgeValue.Convexity,
                },
            )
        )
    return BrepModel(curves=Curves, vertices=Vertices, edges=tuple(Edges))


# every directed boundary and trimming region remains attached to its exact source face
def MapHoleFaces(State: HoleBodyState, BodyId: str, Model: BrepModel) -> BrepModel:
    Table = State.Table
    Coedges = tuple(
        BrepCoedge(
            f"{BodyId}:use:{UseRef}",
            f"{BodyId}:edge:{StableRef(Table, RequireLive(Table, UseRef, CoedgeNode).EdgeRef)}",
            reversed=RequireLive(Table, UseRef, CoedgeNode).Reversed,
            attributes={
                "fusion.asm.slot": UseRef,
                "fusion.asm.partner": StableRef(
                    Table, RequireLive(Table, UseRef, CoedgeNode).Partner
                ),
            },
        )
        for UseRef in State.UseRefs
    )
    Loops = tuple(
        BrepLoop(
            f"{BodyId}:loop:{LoopRef}",
            tuple(f"{BodyId}:use:{UseRef}" for UseRef in ReadHoleUses(Table, LoopRef)),
            attributes={"fusion.asm.slot": LoopRef},
        )
        for LoopRef in State.LoopRefs
    )
    Surfaces = tuple(
        MapHoleSurface(Table, FaceRef, f"{BodyId}:surface:{FaceRef}")
        for FaceRef in State.FaceRefs
    )
    Faces = tuple(
        BrepFace(
            f"{BodyId}:face:{FaceRef}",
            f"{BodyId}:surface:{FaceRef}",
            tuple(
                f"{BodyId}:loop:{LoopRef}" for LoopRef in ReadHoleLoops(Table, FaceRef)
            ),
            same_sense=not RequireLive(Table, FaceRef, FaceNode).Reversed,
            attributes={"fusion.asm.slot": FaceRef},
        )
        for FaceRef in State.FaceRefs
    )
    FaceUses = tuple(
        BrepFaceUse(f"{BodyId}:faceuse:{FaceRef}", f"{BodyId}:face:{FaceRef}")
        for FaceRef in State.FaceRefs
    )
    Shells = (
        BrepShell(f"{BodyId}:shell", tuple(Value.id for Value in FaceUses), True),
    )
    ShellUses = (BrepShellUse(f"{BodyId}:shelluse", Shells[0].id),)
    Regions = (BrepRegion(f"{BodyId}:region", (ShellUses[0].id,), True),)
    Bodies = (
        BrepBody(
            f"{BodyId}:brep",
            (Regions[0].id,),
            design_body_id=BodyId,
            attributes={
                "fusion.asm.slot": State.BodyRef,
                "fusion.asm.entity_tag": RequireLive(
                    Table, State.BodyRef, BodyNode
                ).Prefix.EntityTag,
            },
        ),
    )
    return Replace(
        Model,
        coedges=Coedges,
        loops=Loops,
        surfaces=Surfaces,
        faces=Faces,
        face_uses=FaceUses,
        shells=Shells,
        shell_uses=ShellUses,
        regions=Regions,
        bodies=Bodies,
    )
