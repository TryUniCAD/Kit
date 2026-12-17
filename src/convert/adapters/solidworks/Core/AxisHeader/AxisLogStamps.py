from typing import cast as CastValue

from convert.adapters.solidworks.Archive.Objects.ArchiveNode import ArchiveNode
from convert.adapters.solidworks.Archive.Objects.RuntimeClass import RuntimeClass


# creation records must belong to their containing log rather than reuse another native stamp
def AxisLogStamps(LogNode: ArchiveNode) -> tuple[tuple[int, int, int], ...]:
    Stamps = LogNode.FieldsValue["items"]
    Begin, Boundary = LogNode.StartOffset, LogNode.EndOffset
    if Begin is None or Boundary is None or not isinstance(Stamps, tuple):
        raise ValueError("axis feature log has no bounded stamp list")
    Values: list[tuple[int, int, int]] = []
    for ItemStamp in CastValue(tuple[object, ...], Stamps):
        Stamp = ArchiveNode.RequireNode(ItemStamp)
        if Stamp.ClassValue != RuntimeClass("moStamp_c", 1):
            raise ValueError("axis feature log contains an unsupported stamp")
        Action = Stamp.FieldsValue["f08"]
        Flags = Stamp.FieldsValue["f0c"]
        Provenance = Stamp.FieldsValue["f10"]
        TimeWord = Stamp.FieldsValue["f18"]
        Offset = Stamp.StartOffset
        if (
            not isinstance(Action, int)
            or not 0 <= Action <= 2
            or Stamp.FieldsValue["operation"]
            != ("Created", "Modified", "Deleted")[Action]
            or Flags not in (0, 1)
            or Provenance != 0
            or not isinstance(TimeWord, int)
            or Offset is None
            or not Begin < Offset < Boundary
        ):
            raise ValueError("axis feature stamp action or ownership is invalid")
        Values.append((Action, TimeWord, Offset))
    return tuple(Values)
