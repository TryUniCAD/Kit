from convert.adapters.Fusion.Native.Graph.ExtrudeContext import ExtrudeContext
from convert.adapters.Fusion.Native.Graph.GraphChecks import (
    EmptyFields,
    RequireFields,
    ResolveField,
)
from convert.adapters.Fusion.Native.Graph.NativeGraph import NativeGraph
from convert.adapters.Fusion.Native.Graph.NativeNode import NativeNode
from convert.Formats.Fusion.SegmentCodec.Features.Model.LocalRef import LocalRef


# snapshot roots require reciprocal component cache ownership before geometry can establish their actual source roles
def CheckMirrOwner(
    Graph: NativeGraph, Context: ExtrudeContext, Serializer: NativeNode
) -> None:
    Bodies = ResolveField(Graph, Context.Component, "rCacheBodies", "Bodies")
    RequireFields(
        Bodies,
        {
            "rParent": LocalRef(Context.Component.ObjectId),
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
