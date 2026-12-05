from dataclasses import replace as ReplaceValue
from typing import Mapping as TypeMap

from interchange.Enums.EnumFeatures import FeatureKind
from interchange.Enums.EnumValues import ParameterRole, ValueKind
from interchange.Features.DistanceParam import GetDistParam
from interchange.Features.Planes.FeatureOffsetPlane import OffsetPlane
from interchange.Features.FeatureStep import FeatureStep
from interchange.Features.PlaneExtFrame import GetExtFrame
from interchange.geometry.Models.SupportPlane import SupportPlane
from interchange.geometry.Models.Transform import Transform
from interchange.geometry.Models.VectorSpace import SpaceVector
from interchange.Records.RecordParameter import Parameter


# plane evaluation must follow the actual parent and owned control rather than a saved placement
def GetOffsetFrame(
    StepValue: FeatureStep,
    Definition: OffsetPlane,
    Parameters: TypeMap[str, Parameter],
    Frames: TypeMap[str, SupportPlane],
) -> Transform:
    ParameterValue = Parameters.get(Definition.OffsetParameterId)
    Parent = Frames.get(Definition.ReferencePlaneId)
    if (
        StepValue.kind != FeatureKind.KReference
        or StepValue.suppressed
        or StepValue.configuration_states
        or StepValue.parameter_ids != (Definition.OffsetParameterId,)
        or StepValue.sketch_id is not None
        or StepValue.operation is not None
        or StepValue.OutputBodyIds
        or StepValue.selection_ids
        or Parent is None
        or Definition.SupportPlaneId not in Frames
        or ParameterValue is None
        or ParameterValue.id != Definition.OffsetParameterId
        or ParameterValue.role != ParameterRole.KDriving
        or ParameterValue.expression is not None
    ):
        raise ValueError(
            "offset plane requires one owned driving control and actual parent"
        )
    Magnitude = GetDistParam(
        StepValue, Definition.OffsetParameterId, Parameters, ValueKind.KLength
    )
    if Magnitude <= 0:
        raise ValueError("offset plane requires a positive offset")
    Origin, Normal = GetExtFrame(Parent.transform)
    Result = ReplaceValue(
        Parent.transform,
        origin=SpaceVector(
            *(Value + Magnitude * AxisValue for Value, AxisValue in zip(Origin, Normal))
        ),
    )
    _ = GetExtFrame(Result)
    return Result
