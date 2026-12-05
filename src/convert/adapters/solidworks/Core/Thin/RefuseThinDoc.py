from dataclasses import replace as ReplaceValue

from convert.adapters.solidworks.Container.Format import KPartFormatId
from interchange.Core.Common import FreezeMapping
from interchange.document.Models.DocumentModel import CadDocument
from interchange.Features.FeatureKinds import NativeFeature
from interchange.Records.RecordDiagnostic import Diagnostic


# unsupported thin sources must retain native custody instead of falling through as ordinary solid extrusions
def RefuseThinDoc(
    Document: CadDocument, ThinIds: tuple[str, ...], Reason: str
) -> CadDocument:
    return ReplaceValue(
        Document,
        feature_timeline=tuple(
            (
                ReplaceValue(
                    Value,
                    definition=NativeFeature(
                        KPartFormatId,
                        "moExtruThin_c",
                        FreezeMapping(
                            {
                                "prior_definition": Value.definition,
                                "native_attributes": Value.attributes,
                                "refusal": Reason,
                            }
                        ),
                    ),
                    operation=None,
                    OutputBodyIds=(),
                )
                if Value.id in ThinIds
                else Value
            )
            for Value in Document.feature_timeline
        ),
        diagnostics=(
            *Document.diagnostics,
            Diagnostic("sldprt.thin_semantics_unqualified", Reason),
        ),
        metadata=FreezeMapping(
            {
                **Document.metadata,
                "kit.research_read_status": "unqualified",
                "solidworks.thin_source_intent": "refused",
            }
        ),
    )
