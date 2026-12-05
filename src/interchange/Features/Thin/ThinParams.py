from typing import Mapping as TypeMap

from interchange.Enums.EnumFeatures import BooleanOp, FeatureKind
from interchange.Enums.EnumValues import ParameterRole, ValueKind
from interchange.Features.DistanceParam import GetDistParam
from interchange.Features.FeatureStep import FeatureStep
from interchange.Features.Thin.FeatureThinExt import ThinExtrude
from interchange.Records.RecordParameter import Parameter


# evaluated dimensions must retain their exact owners without replacing either wall control with a cache
def GetThinParams(
    StepValue: FeatureStep,
    Definition: ThinExtrude,
    Parameters: TypeMap[str, Parameter],
) -> tuple[float, float, float]:
    Identities = (
        Definition.DepthParameterId,
        Definition.FirstWallParameterId,
        Definition.SecondWallParameterId,
    )
    if (
        StepValue.kind != FeatureKind.KExtrusion
        or StepValue.operation != BooleanOp.KCreate
        or StepValue.parameter_ids != Identities
    ):
        raise ValueError("thin extrusion requires ordered owned create controls")
    Values: list[float] = []
    for Identity in Identities:
        Param = Parameters.get(Identity)
        if Param is None or Param.role != ParameterRole.KDriving:
            raise ValueError("thin extrusion requires source proven driving controls")
        Values.append(GetDistParam(StepValue, Identity, Parameters, ValueKind.KLength))
    Depth, First, Second = Values
    if Depth <= 0 or First <= 0 or Second < 0:
        raise ValueError("thin extrusion depths and wall widths have invalid signs")
    return Depth, First, Second
