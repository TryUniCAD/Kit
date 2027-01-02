from math import isfinite as IsFinite

from interchange.document.Models.DocumentModel import CadDocument


# a derived length follows its equation so only independent drivers form the editable set
def ReadPartSizes(Document: CadDocument) -> dict[str, float]:
    Sizes: dict[str, float] = {}
    for Parameter in Document.parameters:
        if Parameter.expression is not None:
            continue
        Value = Parameter.value.value
        if type(Value) is not float or not IsFinite(Value) or Value <= 0:
            raise ValueError("Measured part JSON requires positive driving values")
        Sizes[Parameter.id] = Value
    return Sizes
