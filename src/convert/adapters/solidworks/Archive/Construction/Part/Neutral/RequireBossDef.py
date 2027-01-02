from typing import cast as CastValue

from convert.adapters.solidworks.Archive.Construction.Part.Neutral.RequireExtrusion import (
    RequireExtrude,
)
from convert.adapters.solidworks.Archive.Construction.System.PrincipalFrame import (
    PrincipalFrame,
)
from interchange.Features.FeatureExtrude import ExtrudeEnd, ExtrudeFeature
from interchange.Features.FeatureStep import FeatureStep


# blind preparation must retain explicit direction while publication separately requires exact native measurement
def RequireBossDef(FeatureValue: FeatureStep, AxisValue: str = "z") -> ExtrudeFeature:
    Definition = RequireExtrude(FeatureValue)
    if (
        Definition.end_condition != ExtrudeEnd.KBlind
        or type(CastValue(object, Definition.reversed)) is not bool
        or Definition.symmetric
    ):
        raise ValueError(
            "plain boss requires a single blind termination and boolean direction"
        )
    if (
        Definition.direction is not None
        and (
            Definition.direction.x,
            Definition.direction.y,
            Definition.direction.z,
        )
        != PrincipalFrame(AxisValue).NormalValue
    ):
        raise ValueError("plain boss requires the canonical forward plane normal")
    if (
        Definition.second_length is not None
        or Definition.second_end_condition is not None
    ):
        raise ValueError("plain boss does not admit a second direction")
    return Definition
