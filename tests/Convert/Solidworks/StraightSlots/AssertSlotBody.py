from math import pi as HalfTurn

from pytest import approx as Approx

from convert.Commands.Qualified.Slots.SlotPreview import SlotPreview
from interchange.brep.Surfaces.BrepSurfaces import CylinderSurface, PlaneSurface
from interchange.geometry.Models.GeometryCurves import LineGeometry


# the swept rectangle and two half discs determine the solid independently of the sketch solver
def AssertSlotBody(Result: SlotPreview, Spacing: float) -> None:
    Model, Summary = Result.Model, Result.Topology
    (Solid,) = Model.bodies
    assert Model.validate(frozenset((Solid.design_body_id,))) == ()
    assert Summary.valid and Summary.solid_count == Summary.shell_count == 1
    assert len(Model.regions) == 1 and Model.regions[0].solid
    assert len(Model.shells) == 1 and Model.shells[0].closed
    assert Summary.face_count == len(Model.faces) == len(Model.loops) == 6
    assert Summary.edge_count == len(Model.edges) == 12
    assert Summary.vertex_count == len(Model.vertices) == 8
    assert sum(isinstance(Surface, PlaneSurface) for Surface in Model.surfaces) == 4
    Radius, Depth = Result.Design.Width / 2, Result.Design.Depth
    Radii = tuple(
        Surface.radius
        for Surface in Model.surfaces
        if isinstance(Surface, CylinderSurface)
    )
    assert Radii == Approx((Radius, Radius))
    for EdgeValue in Model.edges:
        assert sorted(
            Usage.reversed for Usage in Model.coedges if Usage.edge_id == EdgeValue.id
        ) == [False, True]
    Section = HalfTurn * Radius**2 + 2 * Radius * Spacing
    Perimeter = 2 * (HalfTurn * Radius + Spacing)
    assert Summary.volume == Approx(Section * Depth, rel=1e-10)
    assert Summary.surface_area == Approx(2 * Section + Perimeter * Depth, rel=1e-10)
    assert {
        (Entry.point.x, Entry.point.y, Entry.point.z) for Entry in Model.vertices
    } == {
        (Point.x, Point.y, Height)
        for Entry in Result.Profile.entities
        if not Entry.construction and isinstance(Entry.geometry, LineGeometry)
        for Point in (Entry.geometry.start, Entry.geometry.end)
        for Height in (0.0, Depth)
    }
