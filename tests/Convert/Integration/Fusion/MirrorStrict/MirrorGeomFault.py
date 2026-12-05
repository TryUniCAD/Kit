from dataclasses import replace as Replace

from convert.adapters.Fusion.Native.Mirrors.Geometry.ReadMirrSlots import ReadMirrSlots
from convert.Formats.Fusion.BrepCodec.Journal.Geometry.BodyNode import BodyNode
from convert.Formats.Fusion.BrepCodec.Journal.Geometry.PlaneNode import PlaneNode
from convert.Formats.Fusion.BrepCodec.Journal.Geometry.PointNode import PointNode
from convert.Formats.Fusion.BrepCodec.Journal.Geometry.StraightNode import StraightNode
from convert.Formats.Fusion.BrepCodec.Journal.JournalModel import JournalModel
from convert.Formats.Fusion.BrepCodec.Journal.Planar.MakeLiveTable import MakeLiveTable
from convert.Formats.Fusion.BrepCodec.Journal.Planar.ReadPlacedBody import (
    ReadPlacedBody,
)
from convert.Formats.Fusion.DocumentCodec.EmitParsed import EmitParsed
from convert.Formats.Fusion.DocumentCodec.ReadDocument import ReadDocument


# displaced reflected geometry retains valid manifold volume while contradicting the actual defining plane and exact source reflection
def MirrorGeomFault(Payload: bytes) -> bytes:
    Model = ReadDocument(Payload)
    History = Model.Bodies[0].History
    assert isinstance(History, JournalModel)
    Table = MakeLiveTable(History, None)
    Roots = tuple(
        Index
        for Index in Table.LiveSlots
        if isinstance(Table.Entities[Index], BodyNode)
    )
    assert len(Roots) == 2
    Shell = ReadPlacedBody(Table, Roots[1])
    Owned = ReadMirrSlots(Table, Roots[1])
    Entities = list(History.Entities)
    for SlotRef in Owned:
        Reference = Table.Records[SlotRef]
        Value = Entities[Reference]
        if isinstance(Value, PointNode):
            Entities[Reference] = Replace(
                Value, PositionCm=(Value.PositionCm[0] + 1, *Value.PositionCm[1:])
            )
        elif isinstance(Value, (PlaneNode, StraightNode)):
            Entities[Reference] = Replace(
                Value, OriginCm=(Value.OriginCm[0] + 1, *Value.OriginCm[1:])
            )
    Changed = Replace(History, Entities=tuple(Entities))
    Moved = ReadPlacedBody(MakeLiveTable(Changed, None), Roots[1])
    assert abs(Moved.VolumeCm3 - Shell.VolumeCm3) < 1e-12
    assert Moved.PointsCm != Shell.PointsCm
    return EmitParsed(
        Replace(Model, Bodies=(Replace(Model.Bodies[0], History=Changed),))
    )
