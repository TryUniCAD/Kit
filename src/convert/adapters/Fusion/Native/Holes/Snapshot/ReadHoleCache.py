from convert.adapters.Fusion.Native.Holes.Snapshot.CheckCacheOwner import (
    CheckCacheOwner,
)
from convert.adapters.Fusion.Native.Graph.GraphChecks import (
    LinkedNodes,
    RequireFields,
    ResolveField,
    SameNodes,
)
from convert.adapters.Fusion.Native.Graph.GraphValues import (
    ObjectFields,
    SeriesItems,
    TextValue,
)
from convert.adapters.Fusion.Native.Graph.IntegerValue import IntegerValue
from convert.adapters.Fusion.Native.Graph.NativeGraph import NativeGraph
from convert.adapters.Fusion.Native.Holes.HoleGraphProof import HoleGraphProof
from convert.Formats.Fusion.BrepCodec.Journal.Snapshot.GeometryState import (
    GeometryState,
)
from convert.Formats.Fusion.DocumentCodec.Model.DocumentModel import DocumentModel
from convert.adapters.Fusion.Native.Holes.Snapshot.ReadCacheSlots import ReadCacheSlots
from convert.adapters.Fusion.Native.Holes.Snapshot.ReadCacheGraph import CheckCacheClone


# each saved passive root must be selected by the exact live cache or sketch owner before geometric interpretation
def ReadHoleCache(
    Model: DocumentModel,
    Graph: NativeGraph,
    Proof: HoleGraphProof,
    Snapshot: GeometryState,
) -> tuple[frozenset[int], ...]:
    Source = Proof.Source
    Context = Source.Context
    Serializer = Graph.OneClass("BRepSerializer")
    CheckCacheOwner(Graph, Proof, Serializer)
    if Model.Snapshots[0].Name != "Breps.BlobParts/" + TextValue(
        Serializer.Fields["partName"]
    ):
        raise ValueError("Hole snapshot does not match its selected serializer")
    Generator = ResolveField(
        Graph, Serializer, "topEntityPIDGenerator", "PassiveIdGenerator"
    )
    ScanOrder = tuple(
        IntegerValue(Value) for Value in SeriesItems(Generator.Fields["scanOrderIndex"])
    )
    if (
        len(ScanOrder) not in (6, 7)
        or len(ScanOrder) != Snapshot.Header.RootCount - 1
        or len(set(ScanOrder)) != len(ScanOrder)
        or min(ScanOrder) <= 0
        or IntegerValue(Generator.Fields["nextId"]) <= max(ScanOrder)
        or len(SeriesItems(Generator.Fields["addressOfTopEntities"])) != len(ScanOrder)
    ):
        raise ValueError("Hole snapshot passive allocation differs from its six roles")
    ToolValue = ResolveField(Graph, Source.Feature, "rHoleToolBody", "DcHoleToolBody")
    StockTool = ResolveField(
        Graph, Context.Extrude, "rExtrudeToolBody", "DcExtrudeToolBody"
    )
    (Region,) = Graph.ByClass("SketchRegionRef")
    Caches = tuple(
        Value
        for Owner, FieldName in (
            (ToolValue, "toolbodyCaches"),
            (Source.PointRef, "caches"),
            (Source.AxisRef, "caches"),
            (StockTool, "toolbodyCaches"),
            (Region, "caches"),
        )
        for Value in LinkedNodes(Graph, Owner, FieldName)
        if Value.ClassName == "ETCachedTopology"
    )
    SameNodes(Caches, Graph.ByClass("ETCachedTopology"))
    if len(Caches) != 5:
        raise ValueError(
            "Hole snapshot requires one topology cache for each exact role"
        )
    Scope = {
        "assetId": Model.Asset.AssetId,
        "scopeEntityIdentifier": Context.Component.Fields["persistentId"],
        "scopeIdType": 2,
        "segmentId": 0,
    }
    for Cache, PassiveId in zip(Caches, ScanOrder[:5], strict=True):
        RequireFields(Cache, {"progenitor": None, "cachedEntityId": PassiveId})
        if ObjectFields(Cache.Fields["scope"]) != Scope:
            raise ValueError("Hole snapshot cache targets another component")
    if IntegerValue(Context.Sketch.Fields["bodyId"]) != ScanOrder[5]:
        raise ValueError("Hole snapshot sketch has another passive root")
    Roles = tuple(
        ReadCacheSlots(Snapshot, RootRef)
        for RootRef in range(1, Snapshot.Header.RootCount)
    )
    if any(
        First.intersection(Second)
        for Index, First in enumerate(Roles)
        for Second in Roles[Index + 1 :]
    ) or set().union(*Roles, {0}) != set(range(len(Snapshot.Entities))):
        raise ValueError("Hole snapshot roles share records or leave unowned records")
    CheckCacheClone(Snapshot)
    return Roles
