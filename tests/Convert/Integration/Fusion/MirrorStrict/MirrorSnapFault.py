from dataclasses import replace as Replace

from convert.adapters.Fusion.Native.Holes.Snapshot.ReadCacheSlots import ReadCacheSlots
from convert.Formats.Fusion.BrepCodec.Journal.Geometry.PlaneNode import PlaneNode
from convert.Formats.Fusion.BrepCodec.Journal.Snapshot.GeometryState import (
    GeometryState,
)
from convert.Formats.Fusion.DocumentCodec.EmitParsed import EmitParsed
from convert.Formats.Fusion.DocumentCodec.ReadDocument import ReadDocument


# complete native archives retain valid framing while one actual cache role contradicts the independently authored mirror
def MirrorSnapFault(Payload: bytes, RootRef: int) -> bytes:
    Model = ReadDocument(Payload)
    Snapshot = Model.Snapshots[0].Snapshot
    assert isinstance(Snapshot, GeometryState)
    Owned = ReadCacheSlots(Snapshot, RootRef)
    Entities = list(Snapshot.Entities)
    for Reference in sorted(Owned):
        Value = Entities[Reference]
        if isinstance(Value, PlaneNode):
            Entities[Reference] = Replace(
                Value,
                OriginCm=(
                    Value.OriginCm[0] + Value.Normal[0] * 0.125,
                    Value.OriginCm[1] + Value.Normal[1] * 0.125,
                    Value.OriginCm[2] + Value.Normal[2] * 0.125,
                ),
            )
            break
    else:
        raise ValueError(
            "Mirror snapshot contradiction did not select its cache carrier"
        )
    Altered = Replace(Snapshot, Entities=tuple(Entities))
    return EmitParsed(
        Replace(Model, Snapshots=(Replace(Model.Snapshots[0], Snapshot=Altered),))
    )
