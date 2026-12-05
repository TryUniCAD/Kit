from convert.adapters.Fusion.Native.Mirrors.CheckMirrMatrix import CheckMirrMatrix
from convert.adapters.Fusion.Native.Graph.NativeNode import NativeNode
from convert.adapters.Fusion.Native.Mirrors.ReadMirrCache import ReadMirrCache
from convert.adapters.Fusion.Native.Graph.NativeGraph import NativeGraph
from convert.adapters.Fusion.Native.Mirrors.MirrorProof import MirrorProof
from convert.adapters.Fusion.Native.Graph.ExtrudeContext import ExtrudeContext
from convert.adapters.Fusion.Native.Graph.GraphChecks import (
    LinkedNodes,
    RequireFields,
    ResolveField,
    SameNodes,
)
from convert.adapters.Fusion.Native.Graph.GraphValues import CheckIdentity


# plane cache recipes and matrix caches must exhaust their actual typed reciprocal owners
def CheckMirrRefs(
    Graph: NativeGraph, Context: ExtrudeContext, Proof: MirrorProof
) -> None:
    Place = ResolveField(Graph, Context.SketchFeature, "rSketchPlaneMatrix", "DRMatrix")
    (SketchPlane,) = LinkedNodes(Graph, Place, "dataRefs")
    Recipes: list[NativeNode] = []
    Owners: list[NativeNode] = []
    Caches: list[NativeNode] = []
    for Backend in (SketchPlane, Proof.PlaneBack):
        Recipe = ResolveField(Graph, Backend, "rRecipe", "EntityRecipe")
        Plane = Graph.ResolveId(Recipe.Fields["m_entityId"])
        (Cache,) = LinkedNodes(Graph, Backend, "caches")
        if (
            Cache.ClassName != "ETCachedPlane"
            or Cache.Fields["rCachedGeometry"] != Plane.Fields["plane"]
        ):
            raise ValueError("Mirror plane cache differs from its defining work plane")
        CheckIdentity(Cache.Fields["sketchTransf"])
        Owner = ResolveField(Graph, Cache, "progenitor", "EntityProgenitor")
        Cached = ResolveField(Graph, Owner, "m_entityRecipe", "EntityRecipe")
        RequireFields(Cached, {"m_entityId": Plane.ObjectId})
        Recipes.extend((Recipe, Cached))
        Owners.append(Owner)
        Caches.append(Cache)
    SameNodes(tuple(Caches), Graph.ByClass("ETCachedPlane"))
    PatternCache = ReadMirrCache(Graph, Proof)
    PatternOwner = ResolveField(Graph, PatternCache, "progenitor", "EntityProgenitor")
    Owners.append(PatternOwner)
    Recipes.append(ResolveField(Graph, PatternOwner, "m_entityRecipe", "EntityRecipe"))
    SameNodes(tuple(Recipes), Graph.ByClass("EntityRecipe"))
    SameNodes(tuple(Owners), Graph.ByClass("EntityProgenitor"))
    CheckMirrMatrix(Graph, Context, Proof)
