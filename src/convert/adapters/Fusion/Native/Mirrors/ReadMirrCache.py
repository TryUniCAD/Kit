from convert.adapters.Fusion.Native.Graph.GraphValues import SeriesItems
from convert.adapters.Fusion.Native.Graph.NativeGraph import NativeGraph
from convert.adapters.Fusion.Native.Graph.NativeNode import NativeNode
from convert.adapters.Fusion.Native.Mirrors.MirrorProof import MirrorProof
from convert.Formats.Fusion.EntityCodec.Model.ValuePair import ValuePair
from convert.Formats.Fusion.SegmentCodec.Features.Model.LocalRef import LocalRef


# pattern cache identity belongs to its exact operand collection rather than an arbitrary compatible topology cache
def ReadMirrCache(Graph: NativeGraph, Proof: MirrorProof) -> NativeNode:
    Caches = SeriesItems(Proof.Source.Fields["caches"])
    if len(Caches) != 1 or not isinstance(Caches[0], ValuePair):
        raise ValueError("Mirror requires one typed pattern source cache association")
    Entry = Caches[0]
    Values = SeriesItems(Entry.Second)
    if Entry.First != LocalRef(Proof.Backend.ObjectId) or len(Values) != 1:
        raise ValueError("Mirror pattern cache selects another source operand")
    Cache = Graph.Resolve(Values[0])
    if Cache.ClassName != "ETCachedTopology":
        raise ValueError("Mirror pattern cache is not typed topology")
    return Cache
