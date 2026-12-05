from math import dist as Distance, isclose as IsClose

from convert.adapters.solidworks.Core.Native import NativeModel
from convert.adapters.solidworks.Core.Planes.OffsetPlaneSource import OffsetSource
from convert.adapters.solidworks.Core.Planes.OffsetPlaneParams import MakeOffsetParam
from convert.adapters.solidworks.Core.TypedResolved.NativeNodeId import NativeNodeId
from convert.adapters.solidworks.Core.TypedResolved.NativeNodeSpan import NativeNodeSpan
from interchange.document.Models.DocumentModel import CadDocument
from interchange.Enums.EnumFeatures import FeatureKind
from interchange.Enums.EnumValues import ParameterRole, ValueKind
from interchange.Features.DistanceParam import GetDistParam
from interchange.Features.FeatureStep import FeatureStep
from interchange.Features.PlaneExtAxis import GetExtVector
from interchange.geometry.Models.SupportPlane import SupportPlane
from interchange.Records.RecordParameter import Parameter


# public records must corroborate actual source owners before a live binding can replace them
def CheckOffsetDoc(
    Document: CadDocument, Model: NativeModel, Source: OffsetSource
) -> tuple[FeatureStep, SupportPlane, SupportPlane, Parameter]:
    FeatureId, ParentId = (
        NativeNodeId(Value) for Value in (Source.FeatureValue, Source.ParentValue)
    )
    (StepValue,) = tuple(
        Value
        for Value in Document.feature_timeline
        if Value.id == f"sldprt:feature:{FeatureId}"
    )
    (ParentStep,) = tuple(
        Value
        for Value in Document.feature_timeline
        if Value.id == f"sldprt:feature:{ParentId}"
    )
    (NativeParent,) = tuple(
        Value for Value in Model.planes if Value.object_id == ParentId
    )
    (NativeSupport,) = tuple(
        Value for Value in Model.planes if Value.object_id == FeatureId
    )
    (Support,) = tuple(
        Value
        for Value in Document.support_planes
        if Value.id == f"sldprt:plane:{FeatureId}"
    )
    (Parent,) = tuple(
        Value
        for Value in Document.support_planes
        if Value.id == f"sldprt:plane:{ParentId}"
    )
    Param = MakeOffsetParam(Source)
    (Existing,) = tuple(Value for Value in Document.parameters if Value.id == Param.id)
    Proof = NativeNodeSpan(Source.LinkValue, Source.ParameterValue)
    Start, EndOffset = Proof["offset"], Proof["end"]
    if (
        Existing.owner_id != StepValue.id
        or Existing.role != ParameterRole.KDriving
        or Existing.expression is not None
        or not IsClose(
            GetDistParam(
                StepValue, Existing.id, {Existing.id: Existing}, ValueKind.KLength
            ),
            float(Param.value.value),
            rel_tol=0,
            abs_tol=1e-8,
        )
        or Existing.provenance is None
        or type(Start) is not int
        or type(EndOffset) is not int
        or not any(
            Value.stream == Proof["stream"]
            and Start <= Value.offset
            and Value.offset + Value.length <= EndOffset
            for Value in Existing.provenance.spans
        )
    ):
        raise ValueError(
            "offset public control lacks its exact typed source scalar owner"
        )
    if (
        len(Document.configurations) != 1
        or not NativeParent.principal
        or NativeSupport.principal
        or NativeSupport.reference_ids != (ParentId,)
        or StepValue.input_feature_ids != (ParentStep.id,)
        or ParentStep.order >= StepValue.order
        or ParentStep.suppressed
        or ParentStep.kind != FeatureKind.KReference
        or StepValue.configuration_states
        or StepValue.parameter_ids != (Param.id,)
    ):
        raise ValueError(
            "offset public parent identity differs from actual source datum"
        )
    if (
        Source.GeometryValue.StartOffset is None
        or Source.GeometryValue.EndOffset is None
        or NativeSupport.native_offset is None
        or not Source.GeometryValue.StartOffset
        <= NativeSupport.native_offset
        < Source.GeometryValue.EndOffset
    ):
        raise ValueError(
            "offset native plane provenance is outside its actual source geometry"
        )
    if any(
        Distance(GetExtVector(Actual), Expected) > Tolerance
        for Actual, Expected, Tolerance in (
            (Parent.transform.origin, NativeParent.origin_mm, 1e-8),
            (Parent.transform.x_axis, NativeParent.u_axis, 1e-10),
            (Parent.transform.y_axis, NativeParent.v_axis, 1e-10),
            (Parent.transform.z_axis, NativeParent.normal, 1e-10),
            (Support.transform.origin, NativeSupport.origin_mm, 1e-8),
            (Support.transform.x_axis, NativeSupport.u_axis, 1e-10),
            (Support.transform.y_axis, NativeSupport.v_axis, 1e-10),
            (Support.transform.z_axis, NativeSupport.normal, 1e-10),
            (Source.FrameValue.origin, NativeSupport.origin_mm, 1e-8),
            (Source.FrameValue.x_axis, NativeSupport.u_axis, 1e-10),
            (Source.FrameValue.y_axis, NativeSupport.v_axis, 1e-10),
            (Source.FrameValue.z_axis, NativeSupport.normal, 1e-10),
            (Parent.transform.origin, (0.0, 0.0, 0.0), 1e-8),
            (Parent.transform.x_axis, (1.0, 0.0, 0.0), 1e-10),
            (Parent.transform.y_axis, (0.0, 1.0, 0.0), 1e-10),
            (Parent.transform.z_axis, (0.0, 0.0, 1.0), 1e-10),
        )
    ):
        raise ValueError("offset public frames lack their actual source plane identity")
    return StepValue, Support, Parent, Param
