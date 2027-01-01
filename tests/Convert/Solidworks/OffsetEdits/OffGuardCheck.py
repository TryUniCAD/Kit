from pytest import raises as ExpectError

from convert.api.EditPartSizes import EditPartSizes
from convert.api.PreviewPart import PreviewPart
from convert.api.SetOffsetSide import SetOffsetSide
from interchange.document.Models.DocumentModel import CadDocument


# preview and both edit paths must reject the same stale model without silently repairing its inconsistent fields
def OffGuardCheck(Document: CadDocument) -> None:
    Before = Document.to_json()
    with ExpectError(ValueError):
        _ = PreviewPart(Document)
    with ExpectError(ValueError):
        _ = EditPartSizes(Document, {Document.parameters[0].id: 14.5})
    with ExpectError(ValueError):
        _ = SetOffsetSide(Document, True)
    assert Document.to_json() == Before
