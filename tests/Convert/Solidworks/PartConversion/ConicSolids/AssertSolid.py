from pytest import approx as Approx

from interchange.brep.Surfaces.BrepSurfaces import PlaneSurface
from interchange.brep.Topology.BrepModel import BrepModel
from interchange.document.Models.DocumentModel import CadDocument
from interchange.Features.FeatureExtrude import ExtrudeFeature


# the solid must belong to the same extrusion as the editable sketch and survive neutral replay
def AssertSolid(
    Document: CadDocument,
    Volume: float,
    AreaValue: float,
    Center: tuple[float, float, float],
    Extent: tuple[float, float, float],
    Reversed: bool = False,
) -> BrepModel:
    Model = Document.brep
    assert Model is not None and not Document.brep_payloads
    (Solid,) = Document.bodies
    (Owner,) = (
        Entry
        for Entry in Document.feature_timeline
        if Entry.id == Solid.final_feature_id
    )
    assert Owner.sketch_id == Document.sketches[0].id
    assert (
        isinstance(Owner.definition, ExtrudeFeature)
        and Owner.definition.reversed is Reversed
    )
    assert Model.validate(frozenset((Solid.id,))) == ()
    assert len(Model.bodies) == 1 and Model.bodies[0].design_body_id == Solid.id
    assert len(Model.regions) == 1 and Model.regions[0].solid
    assert len(Model.shells) == 1 and Model.shells[0].closed
    assert sum(isinstance(Value, PlaneSurface) for Value in Model.surfaces) == 2
    for EdgeValue in Model.edges:
        assert sorted(
            Usage.reversed for Usage in Model.coedges if Usage.edge_id == EdgeValue.id
        ) == [False, True]
    Summary = Solid.topology
    assert Summary.valid and Summary.solid_count == Summary.shell_count == 1
    assert Summary.face_count == len(Model.faces) == 3
    assert Summary.vertex_count == len(Model.vertices) == 2
    assert Summary.edge_count == len(Model.edges)
    assert Summary.volume == Approx(Volume, rel=1e-10)
    assert Summary.surface_area == Approx(AreaValue, rel=1e-10)
    assert Solid.attributes["solidworks.body_centroid_mm"] == Approx(Center, abs=1e-9)
    Bounds = Summary.bounding_box
    assert Bounds is not None
    for Point, SignValue in ((Bounds.minimum, -1), (Bounds.maximum, 1)):
        Expected = tuple(
            Origin + SignValue * Width
            for Origin, Width in zip(Center, Extent, strict=True)
        )
        assert (Point.x, Point.y, Point.z) == Approx(Expected, abs=1e-9)
    assert CadDocument.from_json(Document.to_json()) == Document
    return Model
