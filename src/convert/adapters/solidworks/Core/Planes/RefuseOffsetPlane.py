from dataclasses import replace as ReplaceValue

from convert.adapters.solidworks.Container.Format import KPartFormatId
from interchange.Core.Common import FreezeMapping
from interchange.document.Models.DocumentModel import CadDocument
from interchange.Features.FeatureKinds import NativeFeature
from interchange.Records.RecordDiagnostic import Diagnostic


# unsupported offset sources must retain custody and an explicit refusal rather than a static live claim
def RefuseOffset(
    Document: CadDocument, Identities: tuple[str, ...], Reason: str
) -> CadDocument:
    return ReplaceValue(
        Document,
        feature_timeline=tuple(
            (
                ReplaceValue(
                    Value,
                    definition=NativeFeature(
                        KPartFormatId,
                        "moRefPlane_c",
                        FreezeMapping(
                            {
                                "prior_definition": Value.definition,
                                "native_attributes": Value.attributes,
                                "refusal": Reason,
                            }
                        ),
                    ),
                )
                if Value.id in Identities
                else Value
            )
            for Value in Document.feature_timeline
        ),
        diagnostics=(
            *Document.diagnostics,
            Diagnostic("sldprt.offset_plane_semantics_unqualified", Reason),
        ),
        metadata=FreezeMapping(
            {
                **Document.metadata,
                "kit.research_read_status": "unqualified",
                "solidworks.offset_plane_source_intent": "refused",
            }
        ),
    )
