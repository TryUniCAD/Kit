from dataclasses import replace as Replace

from convert.adapters.solidworks.Core.Native import NativeFeature
from convert.adapters.solidworks.Core.NativeMarker import NativeMarker
from convert.adapters.solidworks.Core.ProxyAxes import AxisReference


# the cross stream witness supplements the local archive identity and earlier feature boundary
def BindAxisMarker(
    Marker: NativeMarker,
    SketchOffset: int,
    Owners: dict[int, list[NativeFeature]],
    Anchors: dict[bytes, set[int]],
    Creations: dict[int, tuple[int, str, int]],
    HeaderStream: str,
) -> NativeMarker:
    if Marker.AxisSource is not None or (Reference := AxisReference(Marker)) is None:
        return Marker
    Index, FileId, Producer, TimeWord = Reference
    Prefix = Marker.data[Index : Index + 4]
    Candidates = Owners.get(Producer, [])
    Creation = Creations.get(TimeWord)
    if (
        not Anchors.get(Prefix, set()).difference((Producer,))
        or len(Candidates) != 1
        or Creation is None
    ):
        return Marker
    Owner = Candidates[0]
    Begin, Boundary = Owner.native_offset, Owner.native_end
    Identity, FeatureName, Offset = Creation
    if (
        Begin is None
        or Boundary is None
        or not 0 <= Begin < Boundary <= SketchOffset
        or (Identity, FeatureName) != (Producer, Owner.name)
    ):
        return Marker
    return Replace(
        Marker,
        AxisSource=(Producer, FileId, TimeWord, Marker.offset + Index, Offset),
        AxisSourceStream=HeaderStream,
    )
