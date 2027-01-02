from dataclasses import replace as ReplaceValue

from convert.adapters.solidworks.Core.TypedResolved.Joined.Geometry.WithJoinTrims import (
    WithJoinTrims,
)
from convert.Geometry.Extrude.Polygon.PrismEdges import BuildPrismEdges
from convert.Geometry.Extrude.Polygon.PrismFaces import BuildPrismFaces
from convert.Geometry.Revolve.SweepModel import BuildSweepModel
from interchange.brep.Topology.BrepModel import BrepModel
from interchange.geometry.Models.Transform import KTransformIdentity
from interchange.geometry.Models.VectorPlane import PlaneVector


# the upper prism needs its clockwise lower rim as the inner boundary of the exposed ledge
def JoinShell(
    BodyId: str,
    Outer: tuple[PlaneVector, ...],
    Inner: tuple[PlaneVector, ...],
    Thickness: float,
    Depth: float,
) -> BrepModel:
    Prefix = f"{BodyId}-joined"
    BaseId, RiseId = f"{Prefix}-plate", f"{Prefix}-raised"
    Frame = KTransformIdentity
    BasePoints, BaseLines, BaseEdges = BuildPrismEdges(
        BaseId, Frame, Outer, 0.0, Thickness
    )
    RisePoints, RiseLines, RiseEdges = BuildPrismEdges(
        RiseId, Frame, Inner, Thickness, Depth
    )
    BasePlanes, BaseFaces, BaseLoops, BaseUses = BuildPrismFaces(
        BaseId, Frame, BaseLines, BaseEdges
    )
    RisePlanes, RiseFaces, RiseLoops, RiseUses = BuildPrismFaces(
        RiseId, Frame, RiseLines, RiseEdges
    )
    InnerLoop = ReplaceValue(RiseLoops[0], outer=False)
    Ledge = ReplaceValue(BaseFaces[1], loop_ids=(BaseLoops[1].id, InnerLoop.id))
    Model = BuildSweepModel(
        BodyId,
        Prefix,
        BaseLines + RiseLines,
        BasePlanes + RisePlanes[1:],
        BasePoints + RisePoints,
        BaseEdges + RiseEdges,
        (BaseFaces[0], Ledge, *BaseFaces[2:], *RiseFaces[1:]),
        (*BaseLoops, InnerLoop, *RiseLoops[1:]),
        BaseUses + RiseUses,
    )
    return WithJoinTrims(BodyId, Model)
