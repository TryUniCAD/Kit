from collections.abc import Mapping

from convert.Commands.Qualified.Joined.CheckJoinedEdit import CheckJoinedEdit
from convert.Commands.Qualified.Joined.JoinProjection import CurrentJoined, JoinPreview
from convert.Commands.Qualified.Joined.SetJoinedSizes import SetJoinedSizes
from interchange.document.Models.DocumentModel import CadDocument


# both read projections must produce one portable design with no retained archive or solved body
def ProjectJoined(Document: CadDocument) -> CadDocument:
    Current, _ = CheckJoinedEdit(Document)
    return Current


# simultaneous profile and depth edits must validate against their final shared plate
def EditJoinedPart(
    Document: CadDocument,
    Depths: Mapping[str, float] | None = None,
    *,
    Bounds: Mapping[str, tuple[float, float, float, float]] | None = None,
) -> CadDocument:
    if not Depths and not Bounds:
        raise ValueError("joined edit requires a depth or footprint")
    Current = ProjectJoined(Document)
    Edited = SetJoinedSizes(
        Current, {} if Depths is None else Depths, {} if Bounds is None else Bounds
    )
    _ = CurrentJoined(Edited)
    Edited.assert_valid()
    return Edited


# exact restoration uses the native metre values rather than a rounded user display
def RestoreJoined(Document: CadDocument) -> CadDocument:
    _, Original = CheckJoinedEdit(Document)
    return Original


# the preview is a detached solid with no new file measurement or retained vendor bytes
def PreviewJoined(Document: CadDocument) -> CadDocument:
    Current = ProjectJoined(Document)
    return JoinPreview(Current)
