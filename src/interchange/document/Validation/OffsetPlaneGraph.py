from typing import Mapping as TypeMap

from interchange.Features.FeatureKinds import RefPlaneFeature
from interchange.Features.Planes.FeatureOffsetPlane import OffsetPlane
from interchange.Features.FeatureStep import FeatureStep
from interchange.Enums.EnumFeatures import FeatureKind
from interchange.Records.RecordConfig import Configuration


# plane dependencies must identify one earlier actual producer without relying on vendor labels
def GetOffsetGraph(
    StepValue: FeatureStep,
    Features: TypeMap[str, FeatureStep],
    Configurations: tuple[Configuration, ...],
) -> tuple[str, ...]:
    Definition = StepValue.definition
    if not isinstance(Definition, OffsetPlane):
        return ()
    Outputs = tuple(
        Value
        for Value in Features.values()
        if isinstance(Value.definition, (RefPlaneFeature, OffsetPlane))
        and Value.definition.SupportPlaneId == Definition.SupportPlaneId
    )
    if (
        len(StepValue.input_feature_ids) != 1
        or StepValue.input_feature_ids[0] not in Features
        or len(Outputs) != 1
        or Outputs[0] is not StepValue
    ):
        return (
            f"offset plane {StepValue.id} requires one input and a unique declared output",
        )
    Parent = Features[StepValue.input_feature_ids[0]]
    if (
        Parent.kind != FeatureKind.KReference
        or Parent.suppressed
        or Parent.configuration_states
        or Parent.order >= StepValue.order
        or isinstance(Parent.definition, OffsetPlane)
        or isinstance(Parent.definition, RefPlaneFeature)
        and Parent.definition.SupportPlaneId != Definition.ReferencePlaneId
    ):
        return (
            f"offset plane {StepValue.id} requires an earlier unchained reference input",
        )
    if any(
        any(
            Value.parameter_id == Definition.OffsetParameterId
            for Value in Config.overrides
        )
        or StepValue.id in Config.suppressed_feature_ids
        or Parent.id in Config.suppressed_feature_ids
        for Config in Configurations
    ):
        return (f"offset plane {StepValue.id} has unsupported configuration state",)
    return ()
