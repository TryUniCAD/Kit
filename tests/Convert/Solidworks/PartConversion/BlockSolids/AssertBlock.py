from itertools import product as Product
from math import dist as Distance

from pytest import approx as Approx

from convert import open_document as OpenDocument
from interchange.brep.Curves.BrepCurves import LineCurve
from interchange.brep.Surfaces.BrepSurfaces import PlaneSurface
from interchange.brep.Topology.BrepModel import BrepModel
from interchange.document.Models.DocumentModel import CadDocument


# swapped setbacks preserve area and volume but move the four vertices along the selected edge
def CheckCorners(
    Model: BrepModel,
    Lower: tuple[float, float, float],
    Upper: tuple[float, float, float],
    Shifts: tuple[float, ...],
) -> None:
    Points = [
        (Vertex.point.x, Vertex.point.y, Vertex.point.z) for Vertex in Model.vertices
    ]
    Offsets = {Index: Shift for Index, Shift in enumerate(Shifts) if Shift}
    XBounds, YBounds, ZBounds = zip(Lower, Upper, strict=True)
    for Corner in Product(XBounds, YBounds, ZBounds):
        Clipped = bool(Offsets) and all(
            Corner[Index] == (Lower if Shift > 0 else Upper)[Index]
            for Index, Shift in Offsets.items()
        )
        for Index, Shift in (Offsets.items() if Clipped else ((0, 0.0),)):
            Expected = list(Corner)
            Expected[Index] += Shift
            (Match,) = (Point for Point in Points if Distance(Point, Expected) < 1e-9)
            Points.remove(Match)
    assert not Points


# requesting the boundary must leave the editable dimensions and feature ownership identical to the design only read
def ReadBlock(Payload: bytes) -> CadDocument:
    Document = OpenDocument(Payload, source_format="solidworks.sldprt")
    Design = OpenDocument(
        Payload, source_format="solidworks.sldprt", include_brep=False
    )
    assert Design.brep is None and not Design.brep_payloads
    (Stock,) = Design.bodies
    assert Stock.topology.volume is None and Stock.topology.surface_area is None
    assert "solidworks.body_centroid_mm" not in Stock.attributes
    assert Stock.final_feature_id == Document.bodies[0].final_feature_id
    assert Design.feature_timeline == Document.feature_timeline
    assert (
        Design.sketches == Document.sketches
        and Design.selections == Document.selections
    )
    assert Design.parameters == Document.parameters
    assert CadDocument.from_json(Document.to_json()) == Document
    return Document


# the reported mass must describe the same closed planar body as the reconstructed boundary
def AssertBlock(
    Document: CadDocument,
    Lower: tuple[float, float, float],
    Upper: tuple[float, float, float],
    Volume: float,
    AreaValue: float,
    Center: tuple[float, ...],
    Shifts: tuple[float, ...] = (),
) -> None:
    Model = Document.brep
    assert Model is not None and not Document.brep_payloads
    (Solid,) = Document.bodies
    assert Model.validate(frozenset((Solid.id,))) == ()
    assert len(Model.bodies) == 1 and Model.bodies[0].design_body_id == Solid.id
    assert len(Model.regions) == 1 and Model.regions[0].solid
    assert len(Model.shells) == 1 and Model.shells[0].closed
    Summary = Solid.topology
    assert Summary.valid and Summary.solid_count == Summary.shell_count == 1
    Sides = 5 if Shifts else 4
    assert Summary.face_count == len(Model.faces) == len(Model.loops) == Sides + 2
    assert Summary.edge_count == len(Model.edges) == 3 * Sides
    assert Summary.vertex_count == len(Model.vertices) == 2 * Sides
    assert sum(isinstance(Value, PlaneSurface) for Value in Model.surfaces) == Sides + 2
    assert sum(isinstance(Value, LineCurve) for Value in Model.curves) == 3 * Sides
    for EdgeValue in Model.edges:
        assert sorted(
            Usage.reversed for Usage in Model.coedges if Usage.edge_id == EdgeValue.id
        ) == [False, True]
    CheckCorners(Model, Lower, Upper, Shifts)
    assert Summary.volume == Approx(Volume, rel=1e-10)
    assert Summary.surface_area == Approx(AreaValue, rel=1e-10)
    assert Solid.attributes["solidworks.body_centroid_mm"] == Approx(Center, abs=1e-9)
    Bounds = Summary.bounding_box
    assert Bounds is not None
    for Point, Expected in ((Bounds.minimum, Lower), (Bounds.maximum, Upper)):
        assert (Point.x, Point.y, Point.z) == Approx(Expected, abs=1e-9)
