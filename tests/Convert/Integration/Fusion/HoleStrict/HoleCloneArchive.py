from dataclasses import replace as Replace

from convert.adapters.Fusion.Native.Graph.BuildGraph import BuildGraph
from convert.adapters.Fusion.Native.Graph.GraphChecks import ResolveField
from convert.adapters.Fusion.Native.Graph.GraphValues import SeriesItems
from convert.adapters.Fusion.Native.Graph.IntegerValue import IntegerValue
from convert.adapters.Fusion.Native.Holes.Snapshot.ReadCacheSlots import ReadCacheSlots
from convert.Formats.Fusion.BrepCodec.Journal.Permutation.RemapEntity import RemapEntity
from convert.Formats.Fusion.BrepCodec.Journal.Snapshot.GeometryState import (
    GeometryState,
)
from convert.Formats.Fusion.DocumentCodec.EmitParsed import EmitParsed
from convert.Formats.Fusion.DocumentCodec.ReadDocument import ReadDocument
from convert.Formats.Fusion.EntityCodec.Model.ValueSeries import ValueSeries
from tests.Convert.Api.Fusion.Native.ChangeNative import ChangeField


# a complete genuine archive exercises duplicate ownership through the public reader without changing its original active cache roles
def MakeHoleClone(Payload: bytes) -> bytes:
    Model = ReadDocument(Payload)
    Snapshot = Model.Snapshots[0].Snapshot
    assert isinstance(Snapshot, GeometryState) and Snapshot.Header.RootCount == 7
    Owned = sorted(ReadCacheSlots(Snapshot, 6))
    Original = tuple(
        Index + (1 if Index >= 7 else 0) for Index in range(len(Snapshot.Entities))
    )
    Cloned = list(Original)
    Cloned[6] = 7
    for Index, Reference in enumerate(Value for Value in Owned if Value != 6):
        Cloned[Reference] = len(Snapshot.Entities) + 1 + Index
    Entities = [RemapEntity(Value, Original) for Value in Snapshot.Entities]
    Entities.insert(7, RemapEntity(Snapshot.Entities[6], tuple(Cloned)))
    Entities.extend(
        RemapEntity(Snapshot.Entities[Reference], tuple(Cloned))
        for Reference in Owned
        if Reference != 6
    )
    Snapshot = Replace(
        Snapshot,
        Header=Replace(Snapshot.Header, RootCount=8),
        Entities=tuple(Entities),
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
        ("addressOfTopEntities", ValueSeries((*Addresses, Addresses[-1]))),
    ):
        Model = ChangeField(Model, Generator.ObjectId, FieldName, Value)
    return EmitParsed(
        Replace(Model, Snapshots=(Replace(Model.Snapshots[0], Snapshot=Snapshot),))
    )
