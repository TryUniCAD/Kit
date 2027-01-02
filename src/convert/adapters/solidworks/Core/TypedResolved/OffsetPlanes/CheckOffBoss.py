from convert.adapters.solidworks.Archive.Construction.Blind.BlindZeroFields import (
    KBlindZeroFields,
)
from convert.adapters.solidworks.Archive.Objects.ArchiveNode import ArchiveNode
from convert.adapters.solidworks.Core.TypedResolved.ExtrudeOwner import ExtrudeOwner
from convert.adapters.solidworks.Core.TypedResolved.Lines.IsLineState import IsLineState
from convert.adapters.solidworks.Core.TypedResolved.RequireNative import RequireNative


# datum reversal cannot also reverse the extrusion or activate a second termination
def CheckOffBoss(BossValue: ExtrudeOwner, ProfileValue: ArchiveNode) -> None:
    EndFields = BossValue.EndValue.FieldsValue
    Start = RequireNative(EndFields.get("f140"), "moFromEndSpec_c")
    if (
        BossValue.ProfileValue is not ProfileValue
        or BossValue.ParentsValue != (ProfileValue,)
        or BossValue.IsReversed
        or BossValue.NodeValue.FieldsValue.get("f810") != -1
        or Start.FieldsValue != {"t": 0}
        or any(EndFields.get(NameValue) != 0 for NameValue in KBlindZeroFields)
        or EndFields.get("f128") != 1
        or EndFields.get("f138") is not None
        or EndFields.get("f90") is not None
        or EndFields.get("fa0") != 0.0
        or not IsLineState(EndFields.get("fe0"))
        or not IsLineState(EndFields.get("f100"))
    ):
        raise ValueError("offset sketch requires its own forward blind boss")
