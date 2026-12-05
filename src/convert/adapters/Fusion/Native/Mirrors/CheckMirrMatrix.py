from convert.adapters.Fusion.Native.Graph.GraphChecks import (
    LinkedNodes,
    RequireFields,
    ResolveField,
    SameNodes,
)
from convert.adapters.Fusion.Native.Graph.GraphValues import CheckIdentity
from convert.adapters.Fusion.Native.Graph.NativeGraph import NativeGraph
from convert.adapters.Fusion.Native.Graph.ExtrudeContext import ExtrudeContext
from convert.adapters.Fusion.Native.Mirrors.MirrorProof import MirrorProof


# matrix caches retain exact identity transforms for each selected source and defining plane descriptor
def CheckMirrMatrix(
    Graph: NativeGraph, Context: ExtrudeContext, Proof: MirrorProof
) -> None:
    Place = ResolveField(Graph, Context.SketchFeature, "rSketchPlaneMatrix", "DRMatrix")
    (Profile,) = LinkedNodes(Graph, Context.Extrude, "profileDataRefs")
    Matrices = tuple(
        Cache
        for Owner in (Place, Profile, Proof.Target, Proof.PlaneRef)
        for Cache in LinkedNodes(Graph, Owner, "caches")
    )
    SameNodes(Matrices, Graph.ByClass("ETCachedMatrix3d"))
    for Cache in Matrices:
        RequireFields(Cache, {"progenitor": None})
        CheckIdentity(Cache.Fields["rCachedGeometry"])
        CheckIdentity(Cache.Fields["sketchTransf"])
