from dataclasses import replace as Replace

from convert.adapters.Fusion.Native.Graph.BuildGraph import BuildGraph
from convert.adapters.Fusion.Native.Graph.IntegerValue import IntegerValue
from convert.Formats.Fusion.BrepCodec.Journal.Attributes.TimeAttrib import TimeAttrib
from convert.Formats.Fusion.BrepCodec.Journal.Geometry.BodyNode import BodyNode
from convert.Formats.Fusion.BrepCodec.Journal.JournalModel import JournalModel
from convert.Formats.Fusion.BrepCodec.Journal.Planar.MakeLiveTable import MakeLiveTable
from convert.Formats.Fusion.DocumentCodec.EmitParsed import EmitParsed
from convert.Formats.Fusion.DocumentCodec.ReadDocument import ReadDocument


# historical mirror attribute ownership must be checked even after a later saved revision replaces that physical record
def MirrorPastFault(Payload: bytes) -> bytes:
    Model = ReadDocument(Payload)
    Feature = BuildGraph(Model).OneClass("DcMirrorPattern")
    History = Model.Bodies[0].History
    assert isinstance(History, JournalModel)
    Finished = MakeLiveTable(History, IntegerValue(Feature.Fields["endModelHS"]))
    Current = MakeLiveTable(History, None)
    CurrentRecords = {Current.Records[SlotRef] for SlotRef in Current.LiveSlots}
    Roots = tuple(
        SlotRef
        for SlotRef in Finished.LiveSlots
        if isinstance(Finished.Entities[SlotRef], BodyNode)
    )
    Records = tuple(
        Finished.Records[SlotRef]
        for SlotRef in Finished.LiveSlots
        if isinstance(Finished.Entities[SlotRef], TimeAttrib)
        and Finished.Records[SlotRef] not in CurrentRecords
    )
    assert len(Records) == 1 and len(Roots) == 2
    Entities = list(History.Entities)
    Value = Entities[Records[0]]
    assert isinstance(Value, TimeAttrib)
    Entities[Records[0]] = Replace(Value, Links=Replace(Value.Links, OwnerRef=Roots[1]))
    Changed = Replace(History, Entities=tuple(Entities))
    return EmitParsed(
        Replace(Model, Bodies=(Replace(Model.Bodies[0], History=Changed),))
    )
