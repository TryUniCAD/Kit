from typing import cast as CastValue

from convert.Commands.Qualified.ChangeChamfer import ChangeChamfer
from interchange.document.Models.DocumentModel import CadDocument


# the caller chooses face orientation explicitly because the distance count alone cannot identify its owner
def SetChamferPair(
    Document: CadDocument, Second: float | None, SwapFace: bool
) -> CadDocument:
    if type(CastValue(object, SwapFace)) is not bool:
        raise TypeError("Chamfer face selection must be boolean")
    return ChangeChamfer(Document, Second, SwapFace)
