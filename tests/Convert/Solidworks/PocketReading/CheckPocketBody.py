from math import pi as HalfTurn, tau as FullTurn

from pytest import approx as Approx

from interchange.brep.Curves.BrepCurves import CircleCurve
from interchange.brep.Surfaces.BrepSurfaces import CylinderSurface, PlaneSurface
from interchange.brep.Topology.BrepModel import BrepModel
from interchange.document.Models.DocumentModel import CadDocument
from tests.Convert.Solidworks.PartConversion.CutSolids.CheckCutMass import (
    GetStockBounds,
)
from tests.Convert.Solidworks.PartConversion.CutSolids.CheckCutShape import (
    CheckBodyShape,
)
from tests.Convert.Solidworks.PocketWriting.MakePocketDoc import PocketCase


# both circular rims must be complete periodic edges shared by the wall and their respective planes
def CheckRimEdges(Shape: BrepModel, Model: PocketCase, Depth: float) -> tuple[str, str]:
    Rings = {
        Curve.id: Curve for Curve in Shape.curves if isinstance(Curve, CircleCurve)
    }
    assert len(Rings) == 2
    Levels: dict[str, float] = {}
    for Segment in Shape.edges:
        assert sorted(
            Usage.reversed for Usage in Shape.coedges if Usage.edge_id == Segment.id
        ) == [False, True]
        if Segment.curve_id in Rings:
            Circle = Rings[Segment.curve_id]
            assert (Circle.center.x, Circle.center.y, Circle.radius) == Approx(
                (*Model.Center, Model.Radius), abs=1e-9
            )
            assert Segment.start_vertex_id == Segment.end_vertex_id
            assert Segment.end_parameter - Segment.start_parameter == Approx(
                FullTurn, abs=1e-10
            )
            Levels[Segment.id] = Circle.center.z
    Lower, Upper = sorted(Levels, key=Levels.__getitem__)
    assert (Levels[Lower], Levels[Upper]) == Approx((0.0, Depth), abs=1e-9)
    return Lower, Upper


# only the lower cap loses a disk and the tool ceiling becomes a downward facing floor
def CheckPocketRims(Shape: BrepModel, Model: PocketCase, Depth: float) -> None:
    Opening, Bottom = CheckRimEdges(Shape, Model, Depth)
    (WallSurface,) = (
        Surface for Surface in Shape.surfaces if isinstance(Surface, CylinderSurface)
    )
    assert (WallSurface.origin.x, WallSurface.origin.y, WallSurface.radius) == Approx(
        (*Model.Center, Model.Radius), abs=1e-9
    )
    assert abs(WallSurface.axis.z) == 1
    Planes = {
        Surface.id: Surface
        for Surface in Shape.surfaces
        if isinstance(Surface, PlaneSurface)
    }
    assert len(Planes) == 7
    Horizontal = {
        Planes[Entry.surface_id].origin.z: Entry
        for Entry in Shape.faces
        if Entry.surface_id in Planes and abs(Planes[Entry.surface_id].normal.z) == 1
    }
    Lower, Floor, Upper = (Horizontal[Level] for Level in sorted(Horizontal))
    for Panel, Height, Normal in (
        (Lower, 0.0, -1),
        (Floor, Depth, -1),
        (Upper, Model.StockDepth, 1),
    ):
        Carrier = Planes[Panel.surface_id]
        assert Carrier.origin.z == Approx(Height, abs=1e-9)
        assert Carrier.normal.z * (1 if Panel.same_sense else -1) == Normal
    (Cavity,) = (Entry for Entry in Shape.faces if Entry.surface_id == WallSurface.id)
    assert not Cavity.same_sense and len(Upper.loop_ids) == 1
    Loops = {Entry.id: Entry for Entry in Shape.loops}
    Edges = {Usage.id: Usage.edge_id for Usage in Shape.coedges}
    Rings = {
        Entry.id: Edges[Entry.coedge_ids[0]]
        for Entry in Shape.loops
        if len(Entry.coedge_ids) == 1
    }
    (Inner,) = (Index for Index in Lower.loop_ids if not Loops[Index].outer)
    assert len(Lower.loop_ids) == 2 and Rings[Inner] == Opening
    (FloorId,) = Floor.loop_ids
    assert Loops[FloorId].outer and Rings[FloorId] == Bottom
    assert {Rings[Index] for Index in Cavity.loop_ids} == {Opening, Bottom}


# an off centre removed cylinder moves the centroid away from the pocket without shrinking the stock bounds
def CheckPocketBody(Document: CadDocument, Model: PocketCase, Depth: float) -> None:
    (Solid,) = Document.bodies
    Shape = Document.brep
    assert Shape is not None and not Document.brep_payloads
    assert Shape.validate(frozenset((Solid.id,))) == ()
    assert len(Shape.bodies) == len(Shape.regions) == len(Shape.shells) == 1
    assert len(CheckBodyShape(Shape, Solid, (8, 14, 10))) == len(Shape.faces)
    assert len(Shape.loops) == 10 and len(Shape.coedges) == 28
    CheckPocketRims(Shape, Model, Depth)
    Width, Height, Stock = Model.Width, Model.Height, Model.StockDepth
    Bounds = (-Width / 2, -Height / 2, 0.0, Width / 2, Height / 2, Stock)
    assert GetStockBounds(Solid) == Approx(Bounds, abs=1e-9)
    Original = Width * Height * Stock
    Removed = HalfTurn * Model.Radius**2 * Depth
    Volume = Original - Removed
    StockArea = 2 * (Width * Height + (Width + Height) * Stock)
    assert Solid.topology.volume == Approx(Volume, rel=1e-10)
    assert Solid.topology.surface_area == Approx(
        StockArea + FullTurn * Model.Radius * Depth, rel=1e-10
    )
    Axial = (Original * Stock - Removed * Depth) / (2 * Volume)
    Center = (*(-Value * Removed / Volume for Value in Model.Center), Axial)
    assert Solid.attributes["solidworks.body_centroid_mm"] == Approx(Center, abs=1e-9)
