from convert.adapters.solidworks.Core.Preparation.Readback.IsColdRead import IsColdRead
from convert.Commands.Qualified.Offsets.OffsetInput import KOffReversed, IsOffReverse
from convert.Commands.Qualified.Offsets.OffProjection import OffProjection
from convert.Commands.Qualified.Offsets.OriginalOff import OriginalOff
from convert.Commands.Qualified.Offsets.SetOffSizes import SetOffSizes
from convert.Commands.Qualified.ReadPartSizes import ReadPartSizes
from convert.Commands.Qualified.RestorePart import PartOrigin
from interchange.document.Behavior.DocumentIo import ToJson
from interchange.document.Models.DocumentModel import CadDocument


# both the original and the current projection must agree on every field outside the three drivers and the plane side
def CheckOffEdit(Document: CadDocument) -> CadDocument:
    try:
        Editable = OffProjection(Document) if IsColdRead(Document) else Document
        Locator, Epoch, Recorded = PartOrigin(Editable)
        Reverse = Editable.metadata.get(KOffReversed)
        if type(Reverse) is not bool:
            raise ValueError("Missing original offset side")
        Baseline = SetOffSizes(Editable, Recorded, Reverse)
        Expected = OriginalOff(Baseline, Locator, Epoch)
        if ToJson(Baseline, IndentSize=None) != ToJson(Expected, IndentSize=None):
            raise ValueError("Invalid original offset projection")
        Current = SetOffSizes(Expected, ReadPartSizes(Editable), IsOffReverse(Editable))
        if ToJson(Current, IndentSize=None) != ToJson(Editable, IndentSize=None):
            raise ValueError("Invalid offset edit projection")
        return Current
    except (ArithmeticError, IndexError, KeyError, TypeError) as ErrorInfo:
        raise ValueError("Invalid generated offset edit") from ErrorInfo
