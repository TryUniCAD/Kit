from collections.abc import Callable
from dataclasses import replace as Replace

from convert.Formats.Fusion.HistoryPart import HistoryPart
from convert.Formats.Fusion.Moves.MoveControls import KMoveFeature
from convert.Formats.Fusion.Moves.MoveSnapshot import ReadMoveSnap
from convert.Formats.Fusion.RecordSpan import RecordSpan
from interchange.document.Models.DocumentModel import CadDocument
from interchange.Records.RecordDiagnostic import Diagnostic


# unsupported move variants retain their native history instead of becoming static neutral translations
def ProjectMove(
    Document: CadDocument,
    BulkData: bytes,
    Spans: tuple[RecordSpan, ...],
    History: HistoryPart,
    LoadBlob: Callable[[str], bytes],
) -> CadDocument:
    if Document.assembly is not None or not Document.feature_timeline:
        return Document
    Feature = Document.feature_timeline[-1]
    Origin = Feature.provenance
    if (
        Origin is None
        or not Origin.spans
        or Origin.spans[0].record_kind != KMoveFeature
    ):
        return Document
    try:
        return ReadMoveSnap(Document, BulkData, Spans, History, Feature, LoadBlob)
    except ValueError as ErrorInfo:
        return Replace(
            Document,
            diagnostics=Document.diagnostics
            + (
                Diagnostic(
                    code="fusion.move.unsupported",
                    message=str(ErrorInfo),
                    entity_id=Feature.id,
                    provenance=Origin,
                ),
            ),
        )
