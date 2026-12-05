from dataclasses import replace as ReplaceValue

from convert.adapters.solidworks.Core.Native import NativeModel
from convert.adapters.solidworks.Core.Planes.CheckOffsetPublic import CheckOffsetDoc
from convert.adapters.solidworks.Core.Planes.OffsetPlaneSource import OffsetSource
from convert.adapters.solidworks.Core.TypedResolved.NativeNodeId import NativeNodeId
from convert.adapters.solidworks.Core.TypedResolved.NativeNodeSpan import NativeNodeSpan
from convert.adapters.solidworks.Core.TypedResolved.TypedProvenance import (
    TypedProvenance,
)
from interchange.Core.Common import FreezeMapping
from interchange.document.Models.DocumentModel import CadDocument
from interchange.Features.Planes.FeatureOffsetPlane import OffsetPlane


# the selected definition control and support link must enter the document as one complete change
def BindOffsetPlane(
    Document: CadDocument, Model: NativeModel, Source: OffsetSource
) -> CadDocument:
    StepValue, Support, Parent, Param = CheckOffsetDoc(Document, Model, Source)
    StepValue = ReplaceValue(
        StepValue,
        definition=OffsetPlane(Support.id, Parent.id, Param.id),
        parameter_ids=(Param.id,),
        provenance=TypedProvenance(
            NativeNodeSpan(Source.LinkValue, Source.FeatureValue),
            str(NativeNodeId(Source.FeatureValue)),
        ),
        attributes=FreezeMapping(
            {
                **StepValue.attributes,
                "typed_offset_plane_intent": True,
                "source_qualification": "unqualified",
                "native_construction_flags": {
                    FieldName: Source.GeometryValue.FieldsValue[FieldName]
                    for FieldName in ("fa0", "fa4", "fb4", "has_fa8")
                },
            }
        ),
    )
    return ReplaceValue(
        Document,
        parameters=tuple(
            Param if Value.id == Param.id else Value for Value in Document.parameters
        ),
        support_planes=tuple(
            (
                ReplaceValue(
                    Support, transform=Source.FrameValue, offset_parameter_id=Param.id
                )
                if Value.id == Support.id
                else Value
            )
            for Value in Document.support_planes
        ),
        feature_timeline=tuple(
            StepValue if Value.id == StepValue.id else Value
            for Value in Document.feature_timeline
        ),
        metadata=FreezeMapping(
            {
                **Document.metadata,
                "kit.research_read_status": "unqualified",
                "solidworks.offset_plane_source_intent": "bounded_verified",
                "solidworks.offset_plane_native_output_acceptance": "not_established",
            }
        ),
    )
