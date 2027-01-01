from convert.adapters.solidworks.Archive.Construction.OffsetPlane.OffBaseFrame import (
    OffBaseFrame,
)
from convert.adapters.solidworks.Archive.Construction.OffsetPlane.OffsetFrame import (
    OffsetFrame,
)
from convert.adapters.solidworks.Archive.Construction.OffsetPlane.OffsetInput import (
    OffsetInput,
)
from convert.adapters.solidworks.Archive.Construction.Part.Neutral.ReadCircParams import (
    CheckCircDrive,
)
from convert.adapters.solidworks.Archive.Construction.Part.Neutral.ReadLength import (
    ReadLength,
)
from convert.adapters.solidworks.Archive.Construction.Part.Neutral.ReadPrincAxis import (
    ReadPrincAxis,
)
from convert.adapters.solidworks.Archive.Views.RequireScalar import RequireScalar
from interchange.Enums.EnumFeatures import FeatureKind
from interchange.Enums.EnumValues import ValueKind
from interchange.Features.FeatureKinds import RefPlaneFeature
from interchange.Features.FeatureStep import FeatureStep
from interchange.Features.PlaneExtAxis import GetExtVector
from interchange.geometry.Models.SupportPlane import SupportPlane
from interchange.geometry.Models.Transform import Transform
from interchange.geometry.Models.VectorSpace import SpaceVector
from interchange.Records.RecordParameter import Parameter, ParameterValue


# the datum direction belongs to the signed definition while its editable driver must remain a positive length
def ReadOffIntent(
    StepValue: FeatureStep,
    BaseValue: SupportPlane,
    CarrierValue: SupportPlane,
    Driver: Parameter,
) -> OffsetInput:
    Definition = StepValue.definition
    if (
        type(Definition) is not RefPlaneFeature
        or StepValue.kind != FeatureKind.KReference
        or StepValue.suppressed
        or StepValue.input_feature_ids
        or StepValue.selection_ids
        or StepValue.configuration_states
        or StepValue.OutputBodyIds
        or StepValue.attributes
        or StepValue.operation is not None
        or StepValue.sketch_id is not None
        or StepValue.parameter_ids != (Driver.id,)
        or Definition.reference_plane_id != BaseValue.id
        or Definition.support_plane_id != CarrierValue.id
        or BaseValue.id == CarrierValue.id
        or CarrierValue.name != StepValue.name
        or CarrierValue.offset_parameter_id != Driver.id
        or CarrierValue.support_selection_id is not None
        or CarrierValue.attributes
    ):
        raise ValueError("offset plane requires its own driver and local support")
    CheckCircDrive(Driver, StepValue.id, "D1")
    DistanceValue = ReadLength(Driver.value)
    Offset = Definition.offset
    if (
        type(Offset) is not ParameterValue
        or Offset.kind != ValueKind.KLength
        or Offset.unit not in ("mm", "m")
        or Driver.value.unit != Offset.unit
    ):
        raise ValueError("offset and driving distance require matching metric units")
    Amount = RequireScalar(Offset.value)
    if abs(Amount) != RequireScalar(Driver.value.value):
        raise ValueError("signed plane offset disagrees with its driving distance")
    AmountMm = Amount if Offset.unit == "mm" else RequireScalar(Amount / 0.001)
    Frame = OffsetFrame(OffBaseFrame(ReadPrincAxis(BaseValue.transform)), AmountMm)
    if CarrierValue.transform != Transform(
        SpaceVector(*Frame.OriginValue),
        SpaceVector(*Frame.AxisU),
        SpaceVector(*Frame.AxisV),
        SpaceVector(*Frame.NormalValue),
    ):
        raise ValueError("offset placement contradicts its base and signed distance")
    for PoseValue in (BaseValue.transform, CarrierValue.transform):
        for Vector in (
            PoseValue.origin,
            PoseValue.x_axis,
            PoseValue.y_axis,
            PoseValue.z_axis,
        ):
            _ = GetExtVector(Vector)
    return OffsetInput(StepValue.name, DistanceValue, Amount < 0, 19000)
