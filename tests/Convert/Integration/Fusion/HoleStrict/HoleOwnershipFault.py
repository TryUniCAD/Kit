from dataclasses import replace as Replace

from convert.adapters.Fusion.Native.Graph.BuildGraph import BuildGraph
from convert.Formats.Fusion.BrepCodec.Journal.Geometry.BodyNode import BodyNode
from convert.Formats.Fusion.BrepCodec.Journal.Geometry.FaceNode import FaceNode
from convert.Formats.Fusion.BrepCodec.Journal.Geometry.LumpNode import LumpNode
from convert.Formats.Fusion.BrepCodec.Journal.Geometry.ShellNode import ShellNode
from convert.Formats.Fusion.BrepCodec.Journal.Geometry.TransformNode import (
    TransformNode,
)
from convert.Formats.Fusion.BrepCodec.Journal.Planar.MakeLiveTable import MakeLiveTable
from convert.Formats.Fusion.BrepCodec.Journal.Snapshot.GeometryState import (
    GeometryState,
)
from convert.Formats.Fusion.DocumentCodec.EmitParsed import EmitParsed
from convert.Formats.Fusion.DocumentCodec.ReadDocument import ReadDocument
from convert.Formats.Fusion.Holes.ReadHoleSupport import ReadHoleSupport


# genuine snapshot roots retain complete framing while their otherwise hidden ancestors contradict the selected support ownership
def SheetOwnerFault(Payload: bytes, RootRef: int, Fault: str) -> bytes:
    Model = ReadDocument(Payload)
    Snapshot = Model.Snapshots[0].Snapshot
    assert isinstance(Snapshot, GeometryState)
    Entities = list(Snapshot.Entities)
    FaceValue = Entities[RootRef]
    assert isinstance(FaceValue, FaceNode)
    ShellRef = FaceValue.OwnerShell
    ShellValue = Entities[ShellRef]
    assert isinstance(ShellValue, ShellNode)
    LumpRef = ShellValue.OwnerLump
    LumpValue = Entities[LumpRef]
    assert isinstance(LumpValue, LumpNode)
    BodyRef = LumpValue.OwnerBody
    BodyValue = Entities[BodyRef]
    assert isinstance(BodyValue, BodyNode)
    if Fault == "shell_cycle":
        Entities[ShellRef] = Replace(ShellValue, NextShell=ShellRef)
    elif Fault == "lump_cycle":
        Entities[LumpRef] = Replace(LumpValue, NextLump=LumpRef)
    else:
        Transform = next(
            Value for Value in Entities if isinstance(Value, TransformNode)
        )
        Entities[BodyRef] = Replace(BodyValue, TransformRef=len(Entities))
        Entities.append(Replace(Transform, TranslationCm=(1.0, 0.0, 0.0)))
    Altered = Replace(Snapshot, Entities=tuple(Entities))
    return EmitParsed(
        Replace(Model, Snapshots=(Replace(Model.Snapshots[0], Snapshot=Altered),))
    )


# the final body cannot silently change its physical handle while source selection and serializer ownership still name the original body
def BodyHandleFault(Payload: bytes) -> bytes:
    Model = ReadDocument(Payload)
    Proof, _, _ = ReadHoleSupport(Model, BuildGraph(Model))
    History = Proof.History
    Table = MakeLiveTable(History, History.Stream.CurrentStateId)
    Reference = Table.Records[Proof.BodySlot]
    Value = History.Entities[Reference]
    assert isinstance(Value, BodyNode)
    Entities = list(History.Entities)
    Entities[Reference] = Replace(
        Value,
        Prefix=Replace(Value.Prefix, EntityTag=0 if Value.Prefix.EntityTag else 1),
    )
    Altered = Replace(History, Entities=tuple(Entities))
    return EmitParsed(
        Replace(Model, Bodies=(Replace(Model.Bodies[0], History=Altered),))
    )
