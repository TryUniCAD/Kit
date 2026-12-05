from convert.adapters.Fusion.Native.Graph.GraphChecks import SameNumbers
from convert.Formats.Fusion.BrepCodec.Journal.Geometry.TransformNode import (
    TransformNode,
)
from convert.Formats.Fusion.BrepCodec.Journal.Planar.LiveTable import LiveTable
from convert.Formats.Fusion.BrepCodec.Journal.Planar.RequireLive import RequireLive


# an explicitly stored identity tool transform must be proved before local geometry can stand for document coordinates
def CheckHolePlace(Table: LiveTable, Reference: int) -> None:
    if Reference == -1:
        return
    Value = RequireLive(Table, Reference, TransformNode)
    if Value.HasRotation or Value.HasReflection or Value.HasShear:
        raise ValueError("Hole geometry has an unqualified nonidentity placement")
    SameNumbers(
        (
            *Value.ColumnX,
            *Value.ColumnY,
            *Value.ColumnZ,
            *Value.TranslationCm,
            Value.ScaleFactor,
        ),
        (1, 0, 0, 0, 1, 0, 0, 0, 1, 0, 0, 0, 1),
    )
