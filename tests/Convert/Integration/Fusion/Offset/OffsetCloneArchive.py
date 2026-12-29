from dataclasses import replace as Replace

from convert.adapters.Fusion.Native.Graph.BuildGraph import BuildGraph
from convert.adapters.Fusion.Native.Graph.GraphChecks import ResolveField
from convert.adapters.Fusion.Native.Graph.GraphValues import SeriesItems
from convert.adapters.Fusion.Native.Graph.IntegerValue import IntegerValue
from convert.adapters.Fusion.Native.Offsets.OffsetSnapSlots import OffsetSnapSlots
from convert.Formats.Fusion.BrepCodec.Journal.Permutation.RemapEntity import RemapEntity
from convert.Formats.Fusion.BrepCodec.Journal.Planar.LiveTable import LiveTable
from convert.Formats.Fusion.BrepCodec.Journal.Snapshot.GeometryState import (
    GeometryState,
)
from convert.Formats.Fusion.DocumentCodec.EmitParsed import EmitParsed
from convert.Formats.Fusion.DocumentCodec.ReadDocument import ReadDocument
from convert.Formats.Fusion.EntityCodec.Model.ValueSeries import ValueSeries
from tests.Convert.Api.Fusion.Native.ChangeNative import ChangeField


# a genuine framed baseline gains only a separately allocated copy of its checked sketch without removing any source bytes or guards
def MakeOffsetClone(Payload: bytes) -> bytes:
    Model = ReadDocument(Payload)
    Snapshot = Model.Snapshots[0].Snapshot
    assert isinstance(Snapshot, GeometryState) and Snapshot.Header.RootCount == 5
    Slots = tuple(range(len(Snapshot.Entities)))
    Owned = sorted(
        OffsetSnapSlots(LiveTable(0, Snapshot.Entities, Slots, Slots, Slots), 4)
    )
    Original = tuple(Index + (1 if Index >= 5 else 0) for Index in Slots)
    Cloned = list(Original)
    Cloned[4] = 5
    for Index, Reference in enumerate(Value for Value in Owned if Value != 4):
        Cloned[Reference] = len(Snapshot.Entities) + 1 + Index
    Entities = [RemapEntity(Value, Original) for Value in Snapshot.Entities]
    Entities.insert(5, RemapEntity(Snapshot.Entities[4], tuple(Cloned)))
    Entities.extend(
        RemapEntity(Snapshot.Entities[Reference], tuple(Cloned))
        for Reference in Owned
        if Reference != 4
    )
    Snapshot = Replace(
        Snapshot, Header=Replace(Snapshot.Header, RootCount=6), Entities=tuple(Entities)
    )
    Graph = BuildGraph(Model)
    Generator = ResolveField(
        Graph,
        Graph.OneClass("BRepSerializer"),
        "topEntityPIDGenerator",
        "PassiveIdGenerator",
    )
    ScanOrder = SeriesItems(Generator.Fields["scanOrderIndex"])
    Addresses = SeriesItems(Generator.Fields["addressOfTopEntities"])
    NextValue = max(IntegerValue(Value) for Value in ScanOrder) + 1
    for FieldName, Value in (
        ("nextId", NextValue + 1),
        ("scanOrderIndex", ValueSeries((*ScanOrder, NextValue))),
        (
            "addressOfTopEntities",
            ValueSeries((*Addresses, IntegerValue(Addresses[-1]) + 1)),
        ),
    ):
        Model = ChangeField(Model, Generator.ObjectId, FieldName, Value)
    return EmitParsed(
        Replace(Model, Snapshots=(Replace(Model.Snapshots[0], Snapshot=Snapshot),))
    )
