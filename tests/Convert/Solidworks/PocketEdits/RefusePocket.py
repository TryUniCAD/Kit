from pytest import raises as ExpectError

from convert.api.EditPartSizes import EditPartSizes
from convert.api.PreviewPart import PreviewPart
from interchange.document.Models.DocumentModel import CadDocument


# neither entry point may repair a stale but structurally valid saved design by discarding unsupported state
def RefusePocket(Document: CadDocument) -> None:
    Before = Document.to_json()
    Restored = CadDocument.from_json(Before)
    with ExpectError(ValueError):
        _ = PreviewPart(Restored)
    with ExpectError(ValueError):
        _ = EditPartSizes(Restored, {Restored.parameters[0].id: 19.625})
    assert Restored.to_json() == Before
