from convert.adapters.solidworks.Core.Preparation.Readback.IsColdRead import IsColdRead
from convert.Commands.Qualified.Pockets.OriginalPocket import OriginalPocket
from convert.Commands.Qualified.Pockets.ProjectPocket import PocketProject
from convert.Commands.Qualified.Pockets.SetPocketSizes import SetPocketSizes
from convert.Commands.Qualified.ReadPartSizes import ReadPartSizes
from convert.Commands.Qualified.RestorePart import PartOrigin
from interchange.document.Behavior.DocumentIo import ToJson
from interchange.document.Models.DocumentModel import CadDocument


# comparing both complete projections prevents a stale profile or driver being repaired silently by the next edit
def CheckPocketEdit(Document: CadDocument) -> CadDocument:
    try:
        Editable = PocketProject(Document) if IsColdRead(Document) else Document
        Locator, Epoch, Recorded = PartOrigin(Editable)
        Baseline = SetPocketSizes(Editable, Recorded)
        Expected = OriginalPocket(Baseline, Locator, Epoch)
        if ToJson(Baseline, IndentSize=None) != ToJson(Expected, IndentSize=None):
            raise ValueError("Invalid original pocket projection")
        Current = SetPocketSizes(Expected, ReadPartSizes(Editable))
        if ToJson(Current, IndentSize=None) != ToJson(Editable, IndentSize=None):
            raise ValueError("Invalid edited pocket projection")
        return Current
    except (ArithmeticError, IndexError, KeyError, TypeError) as ErrorInfo:
        raise ValueError("Invalid generated pocket edit") from ErrorInfo
