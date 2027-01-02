from collections.abc import Mapping
from typing import cast as CastValue

from convert.adapters.solidworks.Archive.Construction.Styles.ReadStyleNum import (
    ReadStyleNum,
)
from convert.Commands.Qualified.Pockets.PocketInput import CurrentPocket
from convert.Commands.Qualified.ReadPartSizes import ReadPartSizes
from convert.Commands.Qualified.SetPartSizes import SetPartSizes
from interchange.document.Models.DocumentModel import CadDocument


# simultaneous depth changes may move the floor beyond the old stock but must leave a floor in the new solid
def SetPocketSizes(Document: CadDocument, Changes: Mapping[str, float]) -> CadDocument:
    if not isinstance(CastValue(object, Changes), Mapping):
        raise TypeError("Pocket sizes require a mapping of parameter ids")
    Updates = dict(Changes)
    Sizes = ReadPartSizes(Document)
    if not Updates or not Updates.keys() <= Sizes.keys():
        raise ValueError("Select independent pocket driver ids")
    _ = CurrentPocket(Document)
    for DriverId, Value in Updates.items():
        Length = ReadStyleNum(Value, "Pocket length")
        if Length <= 0.0:
            raise ValueError("Pocket lengths must be positive")
        Sizes[DriverId] = Length
    Edited = SetPartSizes(Document, Sizes)
    _ = CurrentPocket(Edited)
    return Edited
