from pytest import approx as Approx

from interchange.Features.FeatureExtrude import ExtrudeFeature
from interchange.Features.FeatureKinds import RefPlaneFeature
from interchange.document.Models.DocumentModel import CadDocument
from interchange.geometry.Models.GeometryCurves import CircleGeometry


# the plane owns the signed displacement while the radial constraint and forward extrusion own independent positive lengths
def AssertOffEdit(
    Document: CadDocument, Support: str, Signed: float, Radius: float, Depth: float
) -> None:
    Distance, Radial, Length = Document.parameters
    Datum, Extrusion = Document.feature_timeline
    (Sketch,) = Document.sketches
    Parent, Carrier = Document.support_planes
    Definition = Datum.definition
    assert isinstance(Definition, RefPlaneFeature)
    assert (
        Definition.reference_plane_id == Parent.id and Parent.name == f"{Support} Plane"
    )
    assert Definition.support_plane_id == Carrier.id == Sketch.support_plane_id
    assert Carrier.offset_parameter_id == Distance.id
    assert Datum.parameter_ids == (Distance.id,) and Distance.owner_id == Datum.id
    assert Distance.value.value == Approx(abs(Signed), abs=1e-10)
    assert Definition.offset.unit == "mm" and Definition.offset.value == Approx(
        Signed, abs=1e-10
    )
    assert Sketch.parameter_ids == (Radial.id,) and Radial.owner_id == Sketch.id
    (Entity,) = Sketch.entities
    assert isinstance(Entity.geometry, CircleGeometry)
    assert Radial.value.value == Approx(Radius, abs=1e-10)
    assert Entity.geometry.radius == Radial.value.value
    assert (
        Extrusion.input_feature_ids == (Datum.id,) and Extrusion.sketch_id == Sketch.id
    )
    assert Extrusion.parameter_ids == (Length.id,) and Length.owner_id == Extrusion.id
    assert isinstance(Extrusion.definition, ExtrudeFeature)
    assert Extrusion.definition.length == Length.value
    assert Length.value.value == Approx(Depth, abs=1e-10)
    assert not Extrusion.definition.reversed
