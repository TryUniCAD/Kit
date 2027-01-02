from math import tau as FullTurn

from pytest import approx as Approx

from interchange.brep.Curves.BrepCurves import CircleCurve
from interchange.brep.Surfaces.BrepSurfaces import CylinderSurface
from interchange.brep.Topology.BrepModel import BrepModel
from interchange.brep.Topology.BrepTopology import BrepFace
from interchange.Features.FeatureBody import DesignBody
from tests.Convert.Solidworks.PartConversion.CutSolids.CheckCutMass import (
    GetStockBounds,
)
from tests.Convert.Solidworks.StockCut.MakeCutDoc import CutCase


# each summary must match the faces actually reachable through its own body and shell
def CheckBodyShape(
    Model: BrepModel,
    Solid: DesignBody,
    Counts: tuple[int, int, int],
) -> tuple[BrepFace, ...]:
    (Bound,) = (Entry for Entry in Model.bodies if Entry.design_body_id == Solid.id)
    (Region,) = (Entry for Entry in Model.regions if Bound.region_ids == (Entry.id,))
    (ShellUse,) = (
        Entry for Entry in Model.shell_uses if Region.shell_use_ids == (Entry.id,)
    )
    (Shell,) = (Entry for Entry in Model.shells if Entry.id == ShellUse.shell_id)
    assert Region.solid and Shell.closed
    FaceIds = {
        Usage.face_id for Usage in Model.face_uses if Usage.id in Shell.face_use_ids
    }
    Faces = tuple(Entry for Entry in Model.faces if Entry.id in FaceIds)
    LoopIds = {LoopId for Entry in Faces for LoopId in Entry.loop_ids}
    UseIds = {
        UseId
        for Entry in Model.loops
        if Entry.id in LoopIds
        for UseId in Entry.coedge_ids
    }
    EdgeIds = {Entry.edge_id for Entry in Model.coedges if Entry.id in UseIds}
    VertexIds = {
        VertexId
        for Entry in Model.edges
        if Entry.id in EdgeIds
        for VertexId in (Entry.start_vertex_id, Entry.end_vertex_id)
    }
    Summary = Solid.topology
    assert Summary.valid and Summary.solid_count == Summary.shell_count == 1
    assert (len(Faces), len(EdgeIds), len(VertexIds)) == Counts
    assert (Summary.face_count, Summary.edge_count, Summary.vertex_count) == Counts
    Points = tuple(
        (Vertex.point.x, Vertex.point.y, Vertex.point.z)
        for Vertex in Model.vertices
        if Vertex.id in VertexIds
    )
    PointAxes = tuple(zip(*Points, strict=True))
    Bounds = tuple(min(Values) for Values in PointAxes) + tuple(
        max(Values) for Values in PointAxes
    )
    assert Bounds == Approx(GetStockBounds(Solid), abs=1e-9)
    return Faces


# a full hole has two closed circular rims while a notch shares its endpoints with the open side
def CheckCutShape(
    Model: BrepModel, Bodies: tuple[DesignBody, ...], Request: CutCase, Angle: float
) -> None:
    Result, Untouched = Bodies
    assert Model.validate(frozenset((Result.id, Untouched.id))) == ()
    assert len(Model.bodies) == len(Model.regions) == len(Model.shells) == 2
    Enclosed = Angle == FullTurn
    Counts = (7, 14, 10) if Enclosed else (8, 18, 12)
    Faces = CheckBodyShape(Model, Result, Counts)
    Planes = CheckBodyShape(Model, Untouched, (6, 12, 8))
    assert (
        len({Entry.id for Entry in (*Faces, *Planes)})
        == len(Model.faces)
        == Counts[0] + 6
    )
    (WallValue,) = (
        Entry for Entry in Model.surfaces if isinstance(Entry, CylinderSurface)
    )
    (Cavity,) = (Entry for Entry in Faces if Entry.surface_id == WallValue.id)
    assert not Cavity.same_sense
    assert (WallValue.origin.x, WallValue.origin.y, WallValue.radius) == Approx(
        Request.CircleValue, abs=1e-9
    )
    Circles = {
        Entry.id: Entry for Entry in Model.curves if isinstance(Entry, CircleCurve)
    }
    assert sorted(Entry.center.z for Entry in Circles.values()) == Approx(
        (0, Request.StocksValue[0].DepthValue), abs=1e-9
    )
    for EdgeValue in Model.edges:
        assert sorted(
            Usage.reversed for Usage in Model.coedges if Usage.edge_id == EdgeValue.id
        ) == [False, True]
        if EdgeValue.curve_id in Circles:
            assert (EdgeValue.start_vertex_id == EdgeValue.end_vertex_id) is Enclosed
            assert EdgeValue.end_parameter - EdgeValue.start_parameter == Approx(
                Angle, abs=1e-9
            )
