from pytest import approx as Approx

from interchange.Enums.EnumValues import ParameterRole, ValueKind
from interchange.Features.FeatureStep import FeatureStep
from interchange.document.Models.DocumentModel import CadDocument


# each live dimension must retain its positive native length and its own feature despite identical names
def AssertOffDrive(Document: CadDocument, Owner: FeatureStep, Length: float) -> None:
    (ParamId,) = Owner.parameter_ids
    (Driver,) = (Entry for Entry in Document.parameters if Entry.id == ParamId)
    assert Driver.name == "D1" and Driver.owner_id == Owner.id
    assert Driver.role == ParameterRole.KDriving
    assert Driver.value.kind == ValueKind.KLength and Driver.value.unit == "mm"
    assert Driver.value.value == Approx(Length, abs=1e-10)
    assert Driver.attributes["native_unit"] == "m"
    assert Driver.attributes["native_value"] == Approx(Length * 0.001, abs=1e-13)
