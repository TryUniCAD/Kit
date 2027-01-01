from typing import cast as CastValue

from convert.Commands.Qualified.ChangeDepth import ChangeDepth
from interchange.document.Models.DocumentModel import CadDocument


# callers can request a supported equation without constructing expression records or changing the baseline evidence
def SetDepthLink(Document: CadDocument, Linked: bool) -> CadDocument:
    if type(CastValue(object, Linked)) is not bool:
        raise TypeError("Depth linkage must be boolean")
    return ChangeDepth(Document, Linked)
