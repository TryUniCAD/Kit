from dataclasses import replace as ReplaceValue
from math import isfinite as IsFinite

from interchange.Core.Common import FreezeMapping
from interchange.Enums.EnumValues import ParameterRole, ValueKind
from interchange.Features.FeatureStep import FeatureStep
from interchange.Records.RecordParameter import Parameter


# the displayed millimetres can lose a bit so regeneration needs the exact metre value of the same driver
def ReadOffDrive(
    Parameters: tuple[Parameter, ...], Owner: FeatureStep, KindValue: str
) -> tuple[Parameter, Parameter]:
    (DriverId,) = Owner.parameter_ids
    (Driver,) = (Param for Param in Parameters if Param.id == DriverId)
    Native = Driver.attributes.get("native_value")
    if (
        Driver.owner_id != Owner.id
        or Driver.name != "D1"
        or Driver.role != ParameterRole.KDriving
        or Driver.expression is not None
        or Driver.value.kind != ValueKind.KLength
        or Driver.value.unit != "mm"
        or Driver.attributes.get("dimension_kind") != KindValue
        or Driver.attributes.get("native_unit") != "m"
        or Driver.attributes.get("native_role") != "driving"
        or type(Native) is not float
        or not IsFinite(Native)
        or Native <= 0
        or type(Driver.value.value) is not float
        or Driver.value.value != Native / 0.001
    ):
        raise ValueError("SOLIDWORKS offset readback requires each owned driving D1")
    return Driver, ReplaceValue(
        Driver,
        value=ReplaceValue(Driver.value, value=Native, unit="m"),
        attributes=FreezeMapping(),
        provenance=None,
    )
