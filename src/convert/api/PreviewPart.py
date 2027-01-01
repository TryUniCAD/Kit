from convert.Commands.Qualified.PartGeometry import (
    PartGeometry,
    PartSolids,
    PreviewDesign,
)
from interchange.document.Models.DocumentModel import CadDocument


# an editable projection can show the result of its driven sketch without writing or qualifying a new file
def PreviewPart(Document: CadDocument) -> PartGeometry:
    Document.assert_valid()
    try:
        return PartSolids(PreviewDesign(Document))
    except (ArithmeticError, IndexError, KeyError, TypeError) as ErrorInfo:
        raise ValueError("Invalid generated part preview") from ErrorInfo
