from convert.adapters.Fusion.Native.Holes.Geometry.CheckHolePlace import CheckHolePlace
from convert.Formats.Fusion.BrepCodec.Journal.Geometry.BodyNode import BodyNode
from convert.Formats.Fusion.BrepCodec.Journal.Geometry.FaceNode import FaceNode
from convert.Formats.Fusion.BrepCodec.Journal.Geometry.LumpNode import LumpNode
from convert.Formats.Fusion.BrepCodec.Journal.Geometry.ShellNode import ShellNode
from convert.Formats.Fusion.BrepCodec.Journal.Planar.LiveTable import LiveTable
from convert.Formats.Fusion.BrepCodec.Journal.Planar.RequireLive import RequireLive


# face roots need complete reciprocal ancestors and verified placement before local sheet coordinates can represent historical support
def CheckSheetRoot(Table: LiveTable, RootRef: int) -> int:
    RootValue = Table.Entities[RootRef]
    BodyRef = RootRef
    if isinstance(RootValue, FaceNode):
        ShellValue = RequireLive(Table, RootValue.OwnerShell, ShellNode)
        LumpValue = RequireLive(Table, ShellValue.OwnerLump, LumpNode)
        BodyRef = LumpValue.OwnerBody
    BodyValue = RequireLive(Table, BodyRef, BodyNode)
    LumpRef = BodyValue.FirstLump
    LumpValue = RequireLive(Table, LumpRef, LumpNode)
    ShellRef = LumpValue.FirstShell
    ShellValue = RequireLive(Table, ShellRef, ShellNode)
    FaceRef = ShellValue.FirstFace
    FaceValue = RequireLive(Table, FaceRef, FaceNode)
    if (
        LumpValue.OwnerBody != BodyRef
        or LumpValue.NextLump != -1
        or ShellValue.OwnerLump != LumpRef
        or ShellValue.NextShell != -1
        or ShellValue.FirstWire != -1
        or FaceValue.OwnerShell != ShellRef
        or FaceValue.NextFace != -1
        or isinstance(RootValue, FaceNode)
        and FaceRef != RootRef
    ):
        raise ValueError(
            "Hole sheet root has contradictory body lump shell or face ownership"
        )
    CheckHolePlace(Table, BodyValue.TransformRef)
    return FaceRef
