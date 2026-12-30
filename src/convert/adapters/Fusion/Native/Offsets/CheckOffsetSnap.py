from convert.adapters.Fusion.Native.Cuts.CheckCutFace import CheckCutFace
from convert.adapters.Fusion.Native.Cuts.CheckCutSolid import CheckCutSolid
from convert.adapters.Fusion.Native.Cuts.PrismRings import PrismRings
from convert.adapters.Fusion.Native.Cuts.ReadCacheFaces import ReadCacheFaces
from convert.adapters.Fusion.Native.Graph.GraphChecks import (
    EmptyFields,
    LinkedNodes,
    RequireFields,
    ResolveField,
    SameNodes,
)
from convert.adapters.Fusion.Native.Graph.GraphValues import (
    NumberValue,
    ObjectFields,
    SeriesItems,
    TextValue,
)
from convert.adapters.Fusion.Native.Graph.IntegerValue import IntegerValue
from convert.adapters.Fusion.Native.Graph.NativeGraph import NativeGraph
from convert.adapters.Fusion.Native.Graph.NativeNode import NativeNode
from convert.adapters.Fusion.Native.Moves.CheckMoveAux import ReadMoveSnap
from convert.adapters.Fusion.Native.Offsets.OffsetProof import OffsetProof
from convert.adapters.Fusion.Native.Offsets.OffsetSnapSlots import OffsetSnapSlots
from convert.adapters.Fusion.Native.Offsets.ReadOffsetClone import ReadOffsetClone
from convert.adapters.Fusion.Native.Rectangle.RectGeometry import RectGeometry
from convert.adapters.Fusion.Native.SignedPrism.CheckSignedTags import (
    CheckEdgeTags,
    SelectedCurves,
)
from convert.Formats.Fusion.BrepCodec.Journal.Geometry.FaceNode import FaceNode
from convert.Formats.Fusion.BrepCodec.Journal.Geometry.LumpNode import LumpNode
from convert.Formats.Fusion.BrepCodec.Journal.Geometry.ShellNode import ShellNode
from convert.Formats.Fusion.BrepCodec.Journal.Planar.CheckLineEdge import CheckLineEdge
from convert.Formats.Fusion.BrepCodec.Journal.Planar.LiveTable import LiveTable
from convert.Formats.Fusion.BrepCodec.Journal.Planar.RequireLive import RequireLive
from convert.Formats.Fusion.BrepCodec.Journal.Planar.ReadBodyFaces import ReadBodyFaces
from convert.Formats.Fusion.BrepCodec.Journal.Planar.ReadVertexPoint import (
    ReadVertexPoint,
)
from convert.Formats.Fusion.BrepCodec.Models.BrepHeader import BrepHeader
from convert.Formats.Fusion.BrepCodec.Models.FeatureTag import FeatureTag
from convert.Formats.Fusion.DocumentCodec.Model.DocumentModel import DocumentModel
from convert.Formats.Fusion.Holes.HoleOwnerTags import HoleOwnerTags
from convert.Formats.Fusion.SegmentCodec.Features.Model.LocalRef import LocalRef


# passive roots must resolve independently to the selected historical face extrusion tool region and source sketch
def CheckOffsetSnap(
    Model: DocumentModel, Graph: NativeGraph, Proof: OffsetProof, Shape: RectGeometry
) -> None:
    Snapshot = ReadMoveSnap(Model)
    if (
        Snapshot.Header.RootCount not in (5, 6)
        or Snapshot.Header
        != BrepHeader(
            23200,
            Snapshot.Header.RootCount,
            2,
            10,
            1e-6,
            1e-10,
            Snapshot.Header.IntWidth,
        )
        or Snapshot.Header.IntWidth not in (4, 8)
    ):
        raise ValueError(
            "Offset snapshot framing is outside the checked active and retained root profile"
        )
    Slots = tuple(range(len(Snapshot.Entities)))
    Table = LiveTable(Proof.Table.StateId, Snapshot.Entities, Slots, Slots, Slots)
    Roles = ReadOffsetRoots(Model, Graph, Proof, Table, Snapshot.Header.RootCount)
    Depth = NumberValue(Proof.Context.Along.Fields["value"]) * 10
    Rings = PrismRings(tuple(LineValue.start for LineValue in Shape.Lines), 0.0, Depth)
    CheckCutSolid(Table, Roles[1], Rings)
    CheckOffsetTags(Table, Proof, Roles[1])
    Occupied = {0}
    Retained = frozenset[int]()
    for Index, BodySlot in enumerate(Roles):
        Owned = OffsetSnapSlots(Table, BodySlot)
        if Occupied.intersection(Owned):
            raise ValueError("Offset snapshot roles share physical ownership")
        Occupied.update(Owned)
        Retained = frozenset(Owned) if Index == 4 else Retained
        Faces = ReadCacheFaces(Table, BodySlot)
        if Index != 1:
            CheckOffsetRing(Table, Proof, BodySlot, Index, Rings)
        for FaceValue in Faces:
            for UseValue in FaceValue.BoundaryUses:
                CheckLineEdge(Table, UseValue.EdgeRef)
    if Occupied != set(Slots):
        raise ValueError(
            "Offset snapshot retains records outside its active and retained owned roles"
        )
    if Retained and ReadOffsetClone(Snapshot, 4) != ReadOffsetClone(Snapshot, 5):
        raise ValueError(
            "Offset retained root is not the complete selected sketch duplicate"
        )
    CheckEdgeTags(Table, SelectedCurves(Shape), Depth / 10, 6, SectionIds=Retained)


# each cached selected face remains the original historical cap while source sheets retain their own sidedness and station
def CheckOffsetRing(
    Table: LiveTable,
    Proof: OffsetProof,
    BodySlot: int,
    RoleIndex: int,
    Rings: tuple[tuple[tuple[float, float, float], ...], ...],
) -> None:
    Faces = ReadCacheFaces(Table, BodySlot)
    if len(Faces) != 1:
        raise ValueError("Offset snapshot sheet role contains several faces")
    FaceValue = Faces[0]
    NodeValue = RequireLive(Table, FaceValue.FaceRef, FaceNode)
    if NodeValue.DoubleSided is not (RoleIndex == 2):
        raise ValueError("Offset snapshot region and sketch sidedness disagree")
    _ = CheckCutFace(
        Table, FaceValue, (Rings[1] if RoleIndex == 0 else tuple(reversed(Rings[0])),)
    )
    if RoleIndex == 0 and HoleOwnerTags(Table, FaceValue.FaceRef) != HoleOwnerTags(
        Proof.Table, Proof.FaceValue.FaceRef
    ):
        raise ValueError("Offset selected face cache names another predecessor face")


# every active cache must retain its exact component scope while an unused allocation remains explicit for complete retained sheet proof
def ReadOffsetRoots(
    Model: DocumentModel,
    Graph: NativeGraph,
    Proof: OffsetProof,
    Table: LiveTable,
    RootCount: int,
) -> tuple[int, ...]:
    Serializer = Graph.OneClass("BRepSerializer")
    CheckOffsetOwn(Graph, Proof, Serializer)
    if Model.Snapshots[0].Name != "Breps.BlobParts/" + TextValue(
        Serializer.Fields["partName"]
    ):
        raise ValueError("Offset snapshot archive differs from its declared serializer")
    Generator = ResolveField(
        Graph, Serializer, "topEntityPIDGenerator", "PassiveIdGenerator"
    )
    Identities = tuple(
        IntegerValue(Value) for Value in SeriesItems(Generator.Fields["scanOrderIndex"])
    )
    if (
        len(Identities) != RootCount - 1
        or len(set(Identities)) != len(Identities)
        or min(Identities) <= 0
        or IntegerValue(Generator.Fields["nextId"]) <= max(Identities)
        or len(SeriesItems(Generator.Fields["addressOfTopEntities"])) != len(Identities)
    ):
        raise ValueError(
            "Offset snapshot passive identities do not exhaust its declared roots"
        )
    Context = Proof.Context
    ToolValue = ResolveField(
        Graph, Context.Extrude, "rExtrudeToolBody", "DcExtrudeToolBody"
    )
    (FaceCache,) = LinkedNodes(Graph, Proof.Backend, "caches")
    (ToolCache,) = LinkedNodes(Graph, ToolValue, "toolbodyCaches")
    RegionCaches = tuple(
        Value
        for Value in LinkedNodes(Graph, Graph.OneClass("SketchRegionRef"), "caches")
        if Value.ClassName == "ETCachedTopology"
    )
    if len(RegionCaches) != 1:
        raise ValueError("Offset snapshot requires one topology cache per active role")
    SameNodes((FaceCache, ToolCache, *RegionCaches), Graph.ByClass("ETCachedTopology"))
    Scope = ObjectFields(Proof.Backend.Fields["rScope"])
    for Index, Cache in enumerate((FaceCache, ToolCache, *RegionCaches)):
        if (
            Cache.ClassName != "ETCachedTopology"
            or ObjectFields(Cache.Fields["scope"]) != Scope
            or IntegerValue(Cache.Fields["cachedEntityId"]) != Identities[Index]
            or Cache.Fields["progenitor"] is not None
        ):
            raise ValueError(
                "Offset snapshot topology cache has another owner or passive identity"
            )
    if IntegerValue(Context.Sketch.Fields["bodyId"]) != Identities[3]:
        raise ValueError("Offset source sketch cache has another passive root")
    FaceValue = RequireLive(Table, 1, FaceNode)
    Shell = RequireLive(Table, FaceValue.OwnerShell, ShellNode)
    LumpValue = RequireLive(Table, Shell.OwnerLump, LumpNode)
    return LumpValue.OwnerBody, *range(2, RootCount)


# every extrusion tool face naming tag must retain the exact historical predecessor boundary rather than a coincident body shape
def CheckOffsetTags(Table: LiveTable, Proof: OffsetProof, ToolSlot: int) -> None:
    Sources = {
        HoleOwnerTags(Proof.Table, FaceValue.FaceRef): frozenset(
            ReadVertexPoint(Proof.Table, UseValue.StartVertex)
            for UseValue in FaceValue.BoundaryUses
        )
        for FaceValue in ReadBodyFaces(Proof.Table, Proof.BodySlot)
    }
    SeenTags: set[FeatureTag] = set()
    for FaceValue in ReadBodyFaces(Table, ToolSlot):
        TagValue = HoleOwnerTags(Table, FaceValue.FaceRef)
        Points = frozenset(
            ReadVertexPoint(Table, UseValue.StartVertex)
            for UseValue in FaceValue.BoundaryUses
        )
        if TagValue in SeenTags or Sources.get(TagValue) != Points:
            raise ValueError(
                "Offset tool cache face naming differs from its owned predecessor"
            )
        SeenTags.add(TagValue)
    if SeenTags != set(Sources):
        raise ValueError("Offset tool cache leaves historical face names unconsumed")


# saved cache bodies and serializer links must remain reciprocal within the source component and contain no independent physical bodies
def CheckOffsetOwn(
    Graph: NativeGraph, Proof: OffsetProof, Serializer: NativeNode
) -> None:
    Bodies = ResolveField(Graph, Proof.Context.Component, "rCacheBodies", "Bodies")
    RequireFields(
        Bodies,
        {
            "rParent": LocalRef(Proof.Context.Component.ObjectId),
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
