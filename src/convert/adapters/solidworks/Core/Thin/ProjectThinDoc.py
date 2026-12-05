from dataclasses import replace as ReplaceValue

from convert.adapters.solidworks.Container.Container import SldprtArchive
from convert.adapters.solidworks.Core.Native import NativeModel
from convert.adapters.solidworks.Core.Thin.BindThinBody import BindThinBody
from convert.adapters.solidworks.Core.Thin.ReadThinSource import ReadThinSource
from convert.adapters.solidworks.Core.Thin.RefuseThinDoc import RefuseThinDoc
from convert.adapters.solidworks.Core.Thin.ThinParams import MakeThinParams
from convert.adapters.solidworks.Core.Thin.ThinSketch import MakeThinSketch
from convert.adapters.solidworks.Core.TypedResolved.NativeNodeId import NativeNodeId
from convert.adapters.solidworks.Core.TypedResolved.NativeNodeSpan import NativeNodeSpan
from convert.adapters.solidworks.Core.TypedResolved.TypedProvenance import (
    TypedProvenance,
)
from interchange.Core.Common import FreezeMapping
from interchange.document.Models.DocumentModel import CadDocument
from interchange.Enums.EnumFeatures import BooleanOp, FeatureKind
from interchange.Features.Thin.FeatureThinExt import ThinExtrude


# thin source refinement must apply atomically after every live owner and saved face corroborates its intent
def ProjectThinDoc(
    Document: CadDocument,
    Archive: SldprtArchive,
    Model: NativeModel,
    IncludeBrep: bool,
) -> CadDocument:
    ThinIds = tuple(
        f"sldprt:feature:{Value.object_id}"
        for Value in Model.features
        if Value.class_name == "moExtruThin_c"
    )
    if not ThinIds:
        return Document
    try:
        Source = ReadThinSource(Archive, Model.active_configuration_id)
        FeatureId = f"sldprt:feature:{NativeNodeId(Source.FeatureValue)}"
        if ThinIds != (FeatureId,):
            raise ValueError(
                "thin public feature inventory differs from the actual typed root"
            )
        (ExistingStep,) = tuple(
            Value for Value in Document.feature_timeline if Value.id == FeatureId
        )
        (ExistingSketch,) = tuple(
            Value
            for Value in Document.sketches
            if Value.id == f"sldprt:sketch:{NativeNodeId(Source.ProfileValue)}"
        )
        (ExistingBody,) = Document.bodies
        Frames = {Value.id: Value for Value in Document.support_planes}
        if (
            ExistingSketch.support_plane_id not in Frames
            or Frames[ExistingSketch.support_plane_id].transform != Source.FrameValue
        ):
            raise ValueError(
                "thin public support frame differs from its actual source datum"
            )
        Params = MakeThinParams(Source)
        Names = {Value.id for Value in Params}
        if any(
            Value.expression is not None
            for Value in Document.parameters
            if Value.id in Names
        ):
            raise ValueError("thin source expressions are outside the measured domain")
        Sketch = MakeThinSketch(Source, ExistingSketch, Params[3])
        Definition = ThinExtrude(
            Params[0].id,
            Params[1].id,
            Params[2].id,
            Sketch.entities[0].id,
            Source.WallMode,
            Source.AxialReversed,
        )
        Proof = NativeNodeSpan(Source.LinkValue, Source.FeatureValue)
        StepValue = ReplaceValue(
            ExistingStep,
            kind=FeatureKind.KExtrusion,
            input_feature_ids=(f"sldprt:feature:{NativeNodeId(Source.ProfileValue)}",),
            sketch_id=Sketch.id,
            parameter_ids=tuple(Value.id for Value in Params[:3]),
            operation=BooleanOp.KCreate,
            definition=Definition,
            selection_ids=(),
            OutputBodyIds=(ExistingBody.id,),
            provenance=TypedProvenance(Proof, str(NativeNodeId(Source.FeatureValue))),
            attributes=FreezeMapping(
                {
                    **ExistingStep.attributes,
                    "typed_thin_intent": True,
                    "typed_archive_owner": Proof,
                    "native_thin_ancillary_fields": Source.RawFields,
                    "native_d6_activity_qualified": False,
                    "native_d6_independent_edit_qualified": False,
                    "source_qualification": "unqualified",
                }
            ),
        )
        BodyValue, Geometry = BindThinBody(
            Archive,
            Source,
            StepValue,
            Definition,
            Params,
            Sketch,
            Frames,
            ExistingBody,
            IncludeBrep,
        )
        Timeline = tuple(
            (
                StepValue
                if Value.id == StepValue.id
                else (
                    ReplaceValue(Value, parameter_ids=(Params[3].id,))
                    if Value.id == f"sldprt:feature:{NativeNodeId(Source.ProfileValue)}"
                    else Value
                )
            )
            for Value in Document.feature_timeline
        )
        Candidate = ReplaceValue(
            Document,
            parameters=tuple(
                Value for Value in Document.parameters if Value.id not in Names
            )
            + Params,
            sketches=tuple(
                Sketch if Value.id == Sketch.id else Value
                for Value in Document.sketches
            ),
            feature_timeline=Timeline,
            bodies=(BodyValue,),
            brep=Geometry,
            metadata=FreezeMapping(
                {
                    **Document.metadata,
                    "kit.research_read_status": "unqualified",
                    "solidworks.thin_source_intent": "bounded_verified",
                    "solidworks.thin_native_output_acceptance": "not_established",
                }
            ),
        )
        Candidate.assert_valid()
        return Candidate
    except (KeyError, IndexError, TypeError, ValueError, OverflowError) as ErrorInfo:
        return RefuseThinDoc(Document, ThinIds, str(ErrorInfo))
