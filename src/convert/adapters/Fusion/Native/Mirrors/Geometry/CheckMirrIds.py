from convert.adapters.Fusion.Native.Graph.NativeNode import NativeNode
from convert.adapters.Fusion.Native.Graph.NativeGraph import NativeGraph
from convert.adapters.Fusion.Native.Mirrors.MirrorProof import MirrorProof
from convert.adapters.Fusion.Native.Graph.ExtrudeContext import ExtrudeContext
from convert.adapters.Fusion.Native.Graph.GraphChecks import (
    EmptyFields,
    RequireFields,
    ResolveField,
)
from convert.adapters.Fusion.Native.Graph.GraphValues import (
    MappingItems,
    SeriesItems,
)
from convert.adapters.Fusion.Native.Graph.IntegerValue import IntegerValue
from convert.Formats.Fusion.SegmentCodec.Features.Model.LocalRef import LocalRef


# operation identifiers must retain reciprocal feature ownership including the separate reflected occurrence operation
def CheckMirrIds(
    Graph: NativeGraph, Context: ExtrudeContext, Feature: NativeNode, Proof: MirrorProof
) -> tuple[int, int]:
    Manager = ResolveField(
        Graph, Context.Fragment, "rFeatureIdManager", "DcFeatureIdManager"
    )
    RequireFields(Manager, {"rOwnerFragment": LocalRef(Context.Fragment.ObjectId)})
    Forward = MappingItems(Manager.Fields["featureIdMap"])
    Reverse = MappingItems(Manager.Fields["enetityIdMap"])
    Index = {IntegerValue(Value.First): IntegerValue(Value.Second) for Value in Forward}
    Owners = {IntegerValue(Value.First): SeriesItems(Value.Second) for Value in Reverse}
    Occurs = Graph.ByClass("DcPatternBodyOccurrence")
    if (
        len(Index) != len(Forward)
        or len(Owners) != len(Reverse)
        or set(Owners)
        != {
            Context.SketchFeature.ObjectId,
            Context.Extrude.ObjectId,
            Feature.ObjectId,
            Occurs[1].ObjectId,
        }
        or any(not Values for Values in Owners.values())
        or {
            IntegerValue(MapKey): Owner
            for Owner, Values in Owners.items()
            for MapKey in Values
        }
        != Index
    ):
        raise ValueError("Mirror operation allocation is not complete and reciprocal")
    EmptyFields(Manager, ("obsoleteFeatureIds",))
    Operation = MappingItems(Proof.Pattern.Fields["occOperationIdsMap"])[0].Second
    if (
        Index.get(IntegerValue(Operation)) != Occurs[1].ObjectId
        or len(Owners[Feature.ObjectId]) != 1
    ):
        raise ValueError(
            "Mirror result operation does not belong to reflected occurrence"
        )
    return IntegerValue(Owners[Feature.ObjectId][0]), IntegerValue(Operation)
