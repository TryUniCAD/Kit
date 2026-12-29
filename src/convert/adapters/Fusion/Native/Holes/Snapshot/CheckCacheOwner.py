from convert.adapters.Fusion.Native.Graph.GraphChecks import (
    EmptyFields,
    RequireFields,
    ResolveField,
)
from convert.adapters.Fusion.Native.Graph.NativeGraph import NativeGraph
from convert.adapters.Fusion.Native.Graph.NativeNode import NativeNode
from convert.adapters.Fusion.Native.Holes.HoleGraphProof import HoleGraphProof
from convert.Formats.Fusion.SegmentCodec.Features.Model.LocalRef import LocalRef


# cached geometry must belong reciprocally to the component cache collection rather than an unrelated live body serializer
def CheckCacheOwner(
    Graph: NativeGraph, Proof: HoleGraphProof, Serializer: NativeNode
) -> None:
    Component = Proof.Source.Context.Component
    Bodies = ResolveField(Graph, Component, "rCacheBodies", "Bodies")
    RequireFields(
        Bodies,
        {
            "rParent": LocalRef(Component.ObjectId),
            "rBRepSerializer": LocalRef(Serializer.ObjectId),
            "passiveIdGenerator": None,
            "surfaceGroups": None,
            "alterateBodies": False,
            "creationIndex": 0,
            "isVisible": True,
            "selectable": True,
        },
    )
    EmptyFields(Bodies, ("children", "groupChildren"))
    RequireFields(Serializer, {"rBodies": LocalRef(Bodies.ObjectId), "rBody": None})
    EmptyFields(Serializer, ("mapBodyId",))
    Generator = ResolveField(
        Graph, Serializer, "topEntityPIDGenerator", "PassiveIdGenerator"
    )
    RequireFields(Generator, {"rBodies": None, "rBody": None})
