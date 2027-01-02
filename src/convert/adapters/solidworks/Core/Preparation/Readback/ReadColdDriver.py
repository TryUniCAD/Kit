from dataclasses import replace as ReplaceValue

from convert.adapters.solidworks.Core.Preparation.Readback.FindColdMm import (
    FindColdMm,
)
from interchange.Core.Common import FreezeMapping
from interchange.Records.RecordParameter import Parameter


# sweep and chamfer planners divide by one thousand so their driver needs that exact inverse
def ReadColdDriver(Driver: Parameter, OwnerId: str) -> Parameter:
    Native = Driver.attributes.get("native_value")
    Display = Driver.value.value
    if (
        Driver.attributes.get("native_unit") != "m"
        or Driver.value.unit != "mm"
        or type(Native) is not float
        or type(Display) is not float
    ):
        raise ValueError("SOLIDWORKS cold dimension requires its stored metre value")

    # the planner conversion decides which displayed length is the stored one
    return ReplaceValue(
        Driver,
        owner_id=OwnerId,
        value=ReplaceValue(
            Driver.value,
            value=FindColdMm(
                Display,
                lambda LengthValue: LengthValue / 1000.0 == Native,
            ),
        ),
        attributes=FreezeMapping(),
        provenance=None,
    )
