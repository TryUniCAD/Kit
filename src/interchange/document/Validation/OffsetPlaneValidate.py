from math import dist as Distance
from typing import Mapping as TypeMap

from interchange.Features.Planes.FeatureOffsetPlane import OffsetPlane
from interchange.Features.FeatureStep import FeatureStep
from interchange.Features.Planes.OffsetPlaneValues import GetOffsetFrame
from interchange.Features.PlaneExtAxis import GetExtVector
from interchange.Features.PlaneExtFrame import GetExtFrame
from interchange.geometry.Models.SupportPlane import SupportPlane
from interchange.Records.RecordParameter import Parameter


# a live plane must reproduce its complete current frame and retain the same parameter link
def GetOffsetErrors(
    StepValue: FeatureStep,
    Definition: OffsetPlane,
    Parameters: TypeMap[str, Parameter],
    Frames: TypeMap[str, SupportPlane],
) -> tuple[str, ...]:
    try:
        Expected = GetOffsetFrame(StepValue, Definition, Parameters, Frames)
        Support = Frames[Definition.SupportPlaneId]
        _ = GetExtFrame(Support.transform)
        if Support.offset_parameter_id != Definition.OffsetParameterId:
            raise ValueError("offset plane support lost its actual control")
        if Support.support_selection_id is not None or any(
            Distance(GetExtVector(First), GetExtVector(Other)) > Tolerance
            for First, Other, Tolerance in (
                (Expected.origin, Support.transform.origin, 1e-8),
                (Expected.x_axis, Support.transform.x_axis, 1e-10),
                (Expected.y_axis, Support.transform.y_axis, 1e-10),
                (Expected.z_axis, Support.transform.z_axis, 1e-10),
            )
        ):
            raise ValueError(
                "offset plane live control disagrees with its complete frame"
            )
    except (KeyError, TypeError, ValueError, OverflowError) as ErrorInfo:
        return (f"offset plane {StepValue.id} is invalid: {ErrorInfo}",)
    return ()
