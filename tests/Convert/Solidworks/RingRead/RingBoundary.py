from math import pi as PiValue

from pytest import approx as NearValue

from interchange.brep.Surfaces.BrepSurfaces import CylinderSurface, PlaneSurface
from interchange.brep.Topology.BrepModel import BrepModel
from interchange.Features.FeatureBody import DesignBody


# the inner wall must face into the bore and share both circular openings with the planar caps
def AssertBoundary(
    Model: BrepModel, Owner: DesignBody, Sizes: tuple[float, float, float]
) -> None:
    Inner, Outer, Depth = Sizes
    (Result,) = Model.bodies
    (Boundary,) = Model.shells
    (Region,) = Model.regions
    assert Result.design_body_id == Owner.id and Boundary.closed and Region.solid
    assert (len(Model.vertices), len(Model.edges), len(Model.faces)) == (4, 4, 4)
    assert (len(Model.loops), len(Model.coedges)) == (8, 8)
    assert {(Usage.edge_id, Usage.reversed) for Usage in Model.coedges} == {
        (Segment.id, Reverse) for Segment in Model.edges for Reverse in (False, True)
    }
    Faces = {Surface.surface_id: Surface for Surface in Model.faces}
    Loops = {LoopValue.id: LoopValue for LoopValue in Model.loops}
    Cylinders: dict[bool, float] = {}
    Planes: dict[float, float] = {}
    for Surface in Model.surfaces:
        Member = Faces[Surface.id]
        assert tuple(Loops[LoopId].outer for LoopId in Member.loop_ids) == (True, False)
        if isinstance(Surface, CylinderSurface):
            Cylinders[Member.same_sense] = Surface.radius
        else:
            assert isinstance(Surface, PlaneSurface) and Member.same_sense
            Planes[Surface.normal.z] = Surface.origin.z
    assert (Cylinders[False], Cylinders[True]) == NearValue((Inner, Outer), rel=1e-12)
    assert (Planes[-1.0], Planes[1.0]) == NearValue((0.0, Depth), rel=1e-12)


# independent annulus formulas expose a filled bore and incorrect translated bounds
def AssertMeasures(
    Owner: DesignBody, Center: tuple[float, float], Sizes: tuple[float, float, float]
) -> None:
    Inner, Outer, Depth = Sizes
    CenterX, CenterY = Center
    CapArea = PiValue * (Outer**2 - Inner**2)
    WallArea = 2 * PiValue * (Outer + Inner) * Depth
    Summary = Owner.topology
    assert Summary.solid_count == Summary.shell_count == 1
    assert (Summary.vertex_count, Summary.edge_count, Summary.face_count) == (4, 4, 4)
    assert Summary.volume == NearValue(CapArea * Depth, rel=1e-12)
    assert Summary.surface_area == NearValue(2 * CapArea + WallArea, rel=1e-12)
    assert Owner.attributes["solidworks.body_centroid_mm"] == NearValue(
        (CenterX, CenterY, Depth / 2), rel=1e-12
    )
    Bounds = Summary.bounding_box
    assert Bounds is not None
    Minimum, Maximum = Bounds.minimum, Bounds.maximum
    assert (Minimum.x, Minimum.y, Minimum.z) == NearValue(
        (CenterX - Outer, CenterY - Outer, 0), rel=1e-12
    )
    assert (Maximum.x, Maximum.y, Maximum.z) == NearValue(
        (CenterX + Outer, CenterY + Outer, Depth), rel=1e-12
    )
