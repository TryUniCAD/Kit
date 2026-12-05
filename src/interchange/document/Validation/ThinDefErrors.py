from typing import Mapping as TypeMap

from interchange.Features.FeatureStep import FeatureStep
from interchange.Features.Thin.FeatureThinExt import ThinExtrude
from interchange.Features.Thin.ThinValues import GetThinValues
from interchange.geometry.Models.Sketch import Sketch
from interchange.geometry.Models.SupportPlane import SupportPlane
from interchange.Records.RecordParameter import Parameter


# thin definitions must validate their selected open profile and live controls at the document boundary
def GetThinErrors(
    StepValue: FeatureStep,
    Definition: ThinExtrude,
    Parameters: TypeMap[str, Parameter],
    Sketches: TypeMap[str, Sketch],
    Frames: TypeMap[str, SupportPlane],
) -> tuple[str, ...]:
    try:
        _ = GetThinValues(StepValue, Definition, Parameters, Sketches, Frames)
    except (TypeError, ValueError, OverflowError) as ErrorInfo:
        return (f"thin extrusion {StepValue.id} is invalid: {ErrorInfo}",)
    return ()
