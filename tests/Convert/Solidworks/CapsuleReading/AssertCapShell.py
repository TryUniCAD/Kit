from math import pi as HalfTurn

from pytest import approx as Approx

from interchange.brep.Curves.BrepCurves import CircleCurve
from interchange.brep.Surfaces.BrepSurfaces import CylinderSurface, PlaneSurface
from interchange.document.Models.DocumentModel import CadDocument


# each half cylinder must meet both caps along semicircular trims and share opposite edge uses with its neighbours
def AssertCapShell(Document: CadDocument, Radius: float) -> None:
    Model = Document.brep
    assert Model is not None and not Document.brep_payloads
    (Solid,) = Document.bodies
    assert Model.validate(frozenset((Solid.id,))) == ()
    assert len(Model.bodies) == 1 and Model.bodies[0].design_body_id == Solid.id
    assert len(Model.regions) == 1 and Model.regions[0].solid
    assert len(Model.shells) == 1 and Model.shells[0].closed
    Summary = Solid.topology
    assert Summary.valid and Summary.solid_count == Summary.shell_count == 1
    assert Summary.face_count == len(Model.faces) == len(Model.loops) == 6
    assert Summary.edge_count == len(Model.edges) == 12
    assert Summary.vertex_count == len(Model.vertices) == 8
    assert sum(isinstance(Value, PlaneSurface) for Value in Model.surfaces) == 4
    Radii = tuple(
        Value.radius for Value in Model.surfaces if isinstance(Value, CylinderSurface)
    )
    assert Radii == Approx((Radius, Radius), abs=1e-9)
    Circles = {Curve.id for Curve in Model.curves if isinstance(Curve, CircleCurve)}
    assert len(Circles) == 4
    for EdgeValue in Model.edges:
        if EdgeValue.curve_id in Circles:
            assert abs(EdgeValue.end_parameter - EdgeValue.start_parameter) == Approx(
                HalfTurn, abs=1e-10
            )
            Circles.remove(EdgeValue.curve_id)
        assert sorted(
            Usage.reversed for Usage in Model.coedges if Usage.edge_id == EdgeValue.id
        ) == [False, True]
    assert not Circles
