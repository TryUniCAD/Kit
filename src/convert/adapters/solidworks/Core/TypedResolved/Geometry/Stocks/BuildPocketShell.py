from dataclasses import replace as ReplaceValue

from convert.Geometry.Revolve.SweepModel import BuildSweepModel
from interchange.brep.Surfaces.BrepSurfaces import PlaneSurface
from interchange.brep.Topology.BrepModel import BrepModel


# only shared openings become inner loops on stock caps while all other tool faces bound the cavity
def MakePocketShell(
    StockValue: BrepModel,
    ToolValue: BrepModel,
    BodyId: str,
    PrefixValue: str,
    *,
    UpperOnly: bool = False,
    LowerOnly: bool = False,
) -> BrepModel:
    if LowerOnly:
        if UpperOnly:
            raise ValueError("A blind pocket cannot open on both caps")
        Entrances = {0: ToolValue.faces[0]}
    elif UpperOnly:
        (UpperPlane,) = (
            Surface
            for Surface in StockValue.surfaces
            if isinstance(Surface, PlaneSurface)
            and Surface.id == StockValue.faces[1].surface_id
        )
        (UpperTool,) = (
            Surface
            for Surface in ToolValue.surfaces
            if isinstance(Surface, PlaneSurface) and Surface.normal == UpperPlane.normal
        )
        (Opening,) = (
            Panel for Panel in ToolValue.faces if Panel.surface_id == UpperTool.id
        )
        Entrances = {1: Opening}
    else:
        Entrances = {0: ToolValue.faces[0], 1: ToolValue.faces[-1]}
    RimLoops = {
        LoopId for FaceValue in Entrances.values() for LoopId in FaceValue.loop_ids
    }
    if ToolValue.pcurves:
        RimUses = {
            UseId
            for LoopValue in ToolValue.loops
            if LoopValue.id in RimLoops
            for UseId in LoopValue.coedge_ids
        }
        if any(
            Coedge.id in RimUses and Coedge.pcurve_id for Coedge in ToolValue.coedges
        ):
            raise ValueError("Pocket rim pcurves require the stock plane origin")
    RimFaces = {FaceValue.id for FaceValue in Entrances.values()}
    RimSurfaces = {FaceValue.surface_id for FaceValue in Entrances.values()}
    Faces = tuple(
        (
            ReplaceValue(
                FaceValue, loop_ids=(*FaceValue.loop_ids, *Entrances[Index].loop_ids)
            )
            if Index in Entrances
            else FaceValue
        )
        for Index, FaceValue in enumerate(StockValue.faces)
    ) + tuple(
        ReplaceValue(FaceValue, same_sense=not FaceValue.same_sense)
        for FaceValue in ToolValue.faces
        if FaceValue.id not in RimFaces
    )
    Loops = (
        *StockValue.loops,
        *(
            ReplaceValue(
                LoopValue,
                coedge_ids=LoopValue.coedge_ids[::-1],
                outer=LoopValue.outer and LoopValue.id not in RimLoops,
            )
            for LoopValue in ToolValue.loops
        ),
    )
    Coedges = (
        *StockValue.coedges,
        *(
            ReplaceValue(Coedge, reversed=not Coedge.reversed)
            for Coedge in ToolValue.coedges
        ),
    )
    return BuildSweepModel(
        BodyId,
        PrefixValue,
        (*StockValue.curves, *ToolValue.curves),
        (
            *StockValue.surfaces,
            *(
                Surface
                for Surface in ToolValue.surfaces
                if Surface.id not in RimSurfaces
            ),
        ),
        (*StockValue.vertices, *ToolValue.vertices),
        (*StockValue.edges, *ToolValue.edges),
        Faces,
        Loops,
        Coedges,
        PcurvesValue=(*StockValue.pcurves, *ToolValue.pcurves),
    )
