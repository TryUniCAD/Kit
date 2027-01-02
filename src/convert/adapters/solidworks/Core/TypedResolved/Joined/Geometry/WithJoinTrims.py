from dataclasses import replace as ReplaceValue

from convert.adapters.solidworks.Core.TypedResolved.Joined.Geometry.JoinPcurve import (
    JoinPcurve,
)
from interchange.brep.Topology.BrepModel import BrepModel


# the inner ledge loop must use the plate plane even though its edges belong to the raised outline
def WithJoinTrims(BodyId: str, Model: BrepModel) -> BrepModel:
    Curves = {Curve.id: Curve for Curve in Model.curves}
    EdgeLines = {EdgeValue.id: Curves[EdgeValue.curve_id] for EdgeValue in Model.edges}
    Planes = {Plane.id: Plane for Plane in Model.surfaces}
    Loops = {LoopValue.id: LoopValue for LoopValue in Model.loops}
    UsePlanes = {
        OwnerId: Planes[FaceValue.surface_id]
        for FaceValue in Model.faces
        for LoopId in FaceValue.loop_ids
        for OwnerId in Loops[LoopId].coedge_ids
    }
    Trims = tuple(
        JoinPcurve(Coedge.id, UsePlanes[Coedge.id], EdgeLines[Coedge.edge_id])
        for Coedge in Model.coedges
    )
    EdgeUses = tuple(
        ReplaceValue(Coedge, pcurve_id=TrimValue.id)
        for Coedge, TrimValue in zip(Model.coedges, Trims, strict=True)
    )
    Result = ReplaceValue(Model, coedges=EdgeUses, pcurves=Trims)
    Errors = Result.validate(frozenset((BodyId,)))
    if Errors:
        raise ValueError("invalid joined solid: " + "; ".join(Errors))
    return Result
