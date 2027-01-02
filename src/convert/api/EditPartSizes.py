from collections.abc import Mapping
from math import isfinite as IsFinite

from convert.Commands.Qualified.Pockets.PocketInput import HasPocket
from convert.Commands.Qualified.Pockets.CheckPocketEdit import CheckPocketEdit
from convert.Commands.Qualified.Pockets.SetPocketSizes import SetPocketSizes
from convert.Commands.Qualified.Capsules.CapInput import HasCapsule
from convert.Commands.Qualified.Capsules.CheckCapEdit import CheckCapEdit
from convert.Commands.Qualified.Capsules.SetCapDepth import SetCapDepth
from convert.Commands.Qualified.Offsets.CheckOffEdit import CheckOffEdit
from convert.Commands.Qualified.Offsets.OffsetInput import HasOffset
from convert.Commands.Qualified.Offsets.SetOffSizes import SetOffSizes
from convert.Commands.Qualified.ProjectPartJson import (
    KPartEpoch,
    KPartLocator,
    KPartSizes,
)
from convert.Commands.Qualified.ReadPartSizes import ReadPartSizes
from convert.Commands.Qualified.Revolutions.CheckRevEdit import CheckRevEdit
from convert.Commands.Qualified.Revolutions.RevolveInput import HasRevolve, SetRevAngle
from convert.Commands.Qualified.SetPartSizes import SetPartSizes
from interchange.document.Behavior.DocumentIo import ToJson
from interchange.document.Models.DocumentModel import CadDocument


# a partial edit must preserve the baseline evidence and every dimension outside the requested set
def EditPartSizes(Document: CadDocument, Changes: Mapping[str, float]) -> CadDocument:
    Document.assert_valid()
    if HasPocket(Document):
        return SetPocketSizes(CheckPocketEdit(Document), Changes)
    if HasCapsule(Document):
        return SetCapDepth(CheckCapEdit(Document), Changes)
    if HasOffset(Document):
        return SetOffSizes(CheckOffEdit(Document), Changes)
    if HasRevolve(Document):
        return SetRevAngle(CheckRevEdit(Document), Changes)
    if not {KPartEpoch, KPartLocator, KPartSizes}.issubset(Document.metadata):
        raise ValueError("Editing requires a generated SOLIDWORKS part projection")
    Current = ReadPartSizes(Document)
    Updates = dict(Changes)
    if not Updates or not Updates.keys() <= Current.keys():
        raise ValueError("Select independent SOLIDWORKS part parameter IDs")
    for Length in Updates.values():
        if type(Length) not in (int, float) or not IsFinite(Length) or Length <= 0:
            raise ValueError("Part driving values must be finite and positive")
    Settled = SetPartSizes(Document, Current)
    if ToJson(Settled, IndentSize=None) != ToJson(Document, IndentSize=None):
        raise ValueError("Measured part JSON has a stale derived dimension")
    Wanted = {**Current, **{KeyId: float(Value) for KeyId, Value in Updates.items()}}
    Edited = SetPartSizes(Document, Wanted)
    Edited.assert_valid()
    if ReadPartSizes(Edited) != Wanted:
        raise ValueError("Part edit changed the requested driving values")
    return Edited
