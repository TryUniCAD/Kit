from convert.adapters.Fusion.Native.Mirrors.Snapshot.CheckMirrOwner import (
    CheckMirrOwner,
)
from convert.adapters.Fusion.Native.Mirrors.ReadMirrCache import ReadMirrCache
from convert.adapters.Fusion.Native.Graph.NativeGraph import NativeGraph
from convert.adapters.Fusion.Native.Mirrors.MirrorProof import MirrorProof
from convert.Formats.Fusion.BrepCodec.Journal.Snapshot.GeometryState import (
    GeometryState,
)
from convert.adapters.Fusion.Native.Graph.ExtrudeContext import ExtrudeContext
from convert.Formats.Fusion.DocumentCodec.Model.DocumentModel import DocumentModel
from convert.adapters.Fusion.Native.Graph.GraphChecks import (
    LinkedNodes,
    RequireFields,
    ResolveField,
    SameNodes,
)
from convert.adapters.Fusion.Native.Graph.GraphValues import (
    SeriesItems,
    ObjectFields,
    TextValue,
)
from convert.adapters.Fusion.Native.Graph.IntegerValue import IntegerValue


# passive snapshot identities must bind all four roots to their exact pattern tool profile and sketch owners
def ReadMirrRoots(
    Model: DocumentModel,
    Graph: NativeGraph,
    Context: ExtrudeContext,
    Proof: MirrorProof,
    Snapshot: GeometryState,
) -> None:
    Serializer = Graph.OneClass("BRepSerializer")
    CheckMirrOwner(Graph, Context, Serializer)
    if len(Model.Snapshots) != 1 or Model.Snapshots[
        0
    ].Name != "Breps.BlobParts/" + TextValue(Serializer.Fields["partName"]):
        raise ValueError("Mirror snapshot serializer part is not reciprocal")
    Generator = ResolveField(
        Graph, Serializer, "topEntityPIDGenerator", "PassiveIdGenerator"
    )
    ScanOrder = tuple(
        IntegerValue(Value) for Value in SeriesItems(Generator.Fields["scanOrderIndex"])
    )
    if (
        len(ScanOrder) != 4
        or len(set(ScanOrder)) != 4
        or min(ScanOrder) <= 0
        or IntegerValue(Generator.Fields["nextId"]) <= max(ScanOrder)
        or len(SeriesItems(Generator.Fields["addressOfTopEntities"])) != 4
        or Snapshot.Header.RootCount != 5
    ):
        raise ValueError(
            "Mirror snapshot passive roots do not cover four distinct roles"
        )
    PatternCache = ReadMirrCache(Graph, Proof)
    ToolValue = ResolveField(
        Graph, Context.Extrude, "rExtrudeToolBody", "DcExtrudeToolBody"
    )
    Region = Graph.OneClass("SketchRegionRef")
    (ToolCache,) = LinkedNodes(Graph, ToolValue, "toolbodyCaches")
    RegionCaches = tuple(
        Value
        for Value in LinkedNodes(Graph, Region, "caches")
        if Value.ClassName == "ETCachedTopology"
    )
    (RegionCache,) = RegionCaches
    Values = (PatternCache, ToolCache, RegionCache)
    SameNodes(Values, Graph.ByClass("ETCachedTopology"))
    Scope = {
        "assetId": Model.Asset.AssetId,
        "scopeEntityIdentifier": Context.Component.Fields["persistentId"],
        "scopeIdType": 2,
        "segmentId": 0,
    }
    for Cache, Passive in zip(Values, ScanOrder[:3], strict=True):
        if (
            ObjectFields(Cache.Fields["scope"]) != Scope
            or IntegerValue(Cache.Fields["cachedEntityId"]) != Passive
        ):
            raise ValueError("Mirror snapshot cache has another passive root or scope")
    RequireFields(ToolCache, {"progenitor": None})
    RequireFields(RegionCache, {"progenitor": None})
    RecipeOwner = ResolveField(Graph, PatternCache, "progenitor", "EntityProgenitor")
    Recipe = ResolveField(Graph, RecipeOwner, "m_entityRecipe", "EntityRecipe")
    RequireFields(Recipe, {"m_entityId": Context.DcBody.ObjectId})
    if Context.Sketch.Fields["bodyId"] != ScanOrder[3]:
        raise ValueError("Mirror snapshot sketch has another passive root")
