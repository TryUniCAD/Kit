from typing import cast as CastValue

from convert.Commands.Qualified.Offsets.CheckOffEdit import CheckOffEdit
from convert.Commands.Qualified.Offsets.SetOffSizes import SetOffSizes
from interchange.document.Models.DocumentModel import CadDocument


# changing the plane side translates the sketch and boss without reversing the extrusion or negating the driver
def SetOffsetSide(Document: CadDocument, Reverse: bool) -> CadDocument:
    Document.assert_valid()
    if type(CastValue(object, Reverse)) is not bool:
        raise ValueError("Offset plane reversal must be boolean")
    return SetOffSizes(CheckOffEdit(Document), {}, Reverse)
