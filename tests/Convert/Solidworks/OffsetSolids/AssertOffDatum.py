from pytest import approx as Approx

from interchange.Enums.EnumFeatures import FeatureKind
from interchange.Enums.EnumValues import ValueKind
from interchange.Features.FeatureKinds import RefPlaneFeature
from interchange.Features.FeatureStep import FeatureStep
from interchange.document.Models.DocumentModel import CadDocument


# the selected base and the translated sketch carrier must stay distinct even when the offset changes side
def AssertOffDatum(
    Document: CadDocument, Source: CadDocument, Datum: FeatureStep, Signed: float
) -> None:
    Definition = Datum.definition
    assert Datum.kind == FeatureKind.KReference
    assert isinstance(Definition, RefPlaneFeature)
    assert Definition.offset.kind == ValueKind.KLength
    assert Definition.offset.unit == "mm"
    assert Definition.offset.value == Approx(Signed, abs=1e-10)
    Planes = {Entry.id: Entry for Entry in Document.support_planes}
    assert len(Planes) == 4
    Parent = Planes[Definition.reference_plane_id]
    Carrier = Planes[Definition.support_plane_id]
    Principal, Expected = Source.support_planes
    assert Parent.name == Principal.name and Parent.transform == Principal.transform
    assert Parent.offset_parameter_id is None
    assert Carrier.name == Datum.name == Expected.name
    assert Carrier.offset_parameter_id == Datum.parameter_ids[0]
    assert Document.sketches[0].support_plane_id == Carrier.id
    Actual = Carrier.transform
    assert Actual.x_axis == Principal.transform.x_axis
    assert Actual.y_axis == Principal.transform.y_axis
    assert Actual.z_axis == Principal.transform.z_axis
    Point = Actual.origin
    Target = Expected.transform.origin
    assert (Point.x, Point.y, Point.z) == Approx(
        (Target.x, Target.y, Target.z), abs=1e-10
    )
