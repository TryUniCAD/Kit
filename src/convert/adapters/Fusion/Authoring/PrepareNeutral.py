from convert.Formats.Fusion.DocumentCodec.PartFeatures.SpanAuthoring.SpanFinishMode import (
    KSpanFinishMode,
)
from interchange.document.Models.DocumentModel import CadDocument

from convert.adapters.Fusion.Authoring.SpanCandidate import SpanCandidate


# prepare and verify one exact archive before any destination or measurement is involved
def PrepareNeutral(
    Document: CadDocument, *, FinishMode: KSpanFinishMode = "shared"
) -> SpanCandidate:
    from convert.adapters.base.ReadOptions import ReadOptions
    from convert.adapters.Fusion.Authoring.SpanAdmission.ReadSpanSpec import (
        CheckSpanRead,
        ReadSpanSpec,
    )
    from convert.adapters.Fusion.Bridge.ReadStrict import ReadStrict
    from convert.Formats.Fusion.DocumentCodec.PartFeatures.SpanAuthoring.PrepareSpan import (
        PrepareSpan,
    )

    Request = ReadSpanSpec(Document)
    Candidate = SpanCandidate(PrepareSpan(Request, FinishMode=FinishMode))
    Decoded = ReadStrict(Candidate.Payload, ReadOptions())
    if Decoded.source.sha256 != Candidate.Digest:
        raise ValueError("Fusion span readback did not bind the exact candidate")
    CheckSpanRead(Request, Document, Decoded)
    return Candidate
