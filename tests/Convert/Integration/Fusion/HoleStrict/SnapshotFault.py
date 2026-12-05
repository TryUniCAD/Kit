from dataclasses import replace as Replace

from convert.adapters.Fusion.Native.Holes.Snapshot.ReadCacheSlots import ReadCacheSlots
from convert.Formats.Fusion.BrepCodec.Journal.Geometry.ConeNode import ConeNode
from convert.Formats.Fusion.BrepCodec.Journal.Geometry.PlaneNode import PlaneNode
from convert.Formats.Fusion.BrepCodec.Journal.Snapshot.GeometryState import (
    GeometryState,
)
from convert.Formats.Fusion.DocumentCodec.EmitParsed import EmitParsed
from convert.Formats.Fusion.DocumentCodec.ReadDocument import ReadDocument


# complete native archives retain valid framing while one actual cache role contradicts the independently authored hole
def SnapshotFault(Payload: bytes, RootRef: int) -> bytes:
    Model = ReadDocument(Payload)
    Snapshot = Model.Snapshots[0].Snapshot
    assert isinstance(Snapshot, GeometryState)
    Owned = ReadCacheSlots(Snapshot, RootRef)
    Entities = list(Snapshot.Entities)
    for Reference in sorted(Owned):
        Value = Entities[Reference]
        if RootRef == 1 and isinstance(Value, ConeNode):
            Entities[Reference] = Replace(
                Value,
                MajorAxisCm=(
                    Value.MajorAxisCm[0] * 1.1,
                    Value.MajorAxisCm[1],
                    Value.MajorAxisCm[2],
                ),
            )
            break
        if RootRef != 1 and isinstance(Value, PlaneNode):
            Entities[Reference] = Replace(
                Value,
                OriginCm=(
                    Value.OriginCm[0],
                    Value.OriginCm[1],
                    Value.OriginCm[2] + 0.125,
                ),
            )
            break
    else:
        raise ValueError("Hole snapshot contradiction did not select its cache carrier")
    Altered = Replace(Snapshot, Entities=tuple(Entities))
    return EmitParsed(
        Replace(Model, Snapshots=(Replace(Model.Snapshots[0], Snapshot=Altered),))
    )
