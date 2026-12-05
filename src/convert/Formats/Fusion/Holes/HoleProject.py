from dataclasses import replace as Replace
from hashlib import sha256 as ShaDigest

from convert.Formats.Fusion.DocumentCodec.ReadDocument import ReadDocument
from convert.Formats.Fusion.HistoryPart import HistoryPart
from convert.Formats.Fusion.Holes.ReadHoleIntent import ReadHoleIntent
from interchange.document.Models.DocumentModel import CadDocument
from interchange.Records.RecordDiagnostic import Diagnostic


# partial hole intent has its own explicit failure boundary and cannot promote unrelated body or strict auxiliary domains
def ProjectHole(Document: CadDocument, History: HistoryPart) -> CadDocument:
    if Document.assembly is not None or not Document.feature_timeline:
        return Document
    StepValue = Document.feature_timeline[-1]
    if (
        StepValue.provenance is None
        or not StepValue.provenance.spans
        or StepValue.provenance.spans[0].record_kind
        != "1C037A07-4A15-43F6-ABFC-BBF61B9038D4"
    ):
        return Document
    try:
        Payloads = tuple(
            Value
            for Value in Document.brep_payloads
            if Value.kind == "native_document" and Value.format_id == "fusion.f3d"
        )
        if len(Payloads) != 1 or Payloads[0].data is None:
            raise ValueError("Hole intent source archive custody differs")
        DataValue = Payloads[0].data
        if (
            ShaDigest(DataValue).hexdigest() != Document.source.sha256
            or Payloads[0].sha256 != Document.source.sha256
        ):
            raise ValueError("Hole intent source archive custody differs")
        return ReadHoleIntent(Document, ReadDocument(DataValue), History)
    except (ValueError, KeyError, TypeError) as ErrorInfo:
        return Replace(
            Document,
            diagnostics=Document.diagnostics
            + (
                Diagnostic(
                    code="fusion.hole.intent_unsupported",
                    message=str(ErrorInfo),
                    entity_id=StepValue.id,
                    provenance=StepValue.provenance,
                ),
            ),
        )
