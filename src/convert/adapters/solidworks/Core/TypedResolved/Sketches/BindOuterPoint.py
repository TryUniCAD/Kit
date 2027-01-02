from collections.abc import Mapping, Sequence
from dataclasses import replace as Replace

from convert.adapters.solidworks.Archive.Objects.ArchiveNode import ArchiveNode
from convert.adapters.solidworks.Archive.Views.RequireScalar import RequireScalar
from convert.adapters.solidworks.Core.Native import NativeFeature, NativeSketch
from convert.adapters.solidworks.Core.NativeMarker import NativeMarker
from convert.adapters.solidworks.Core.TypedResolved.Lines.LineIndex import LineIndex
from convert.adapters.solidworks.Core.TypedResolved.NativeRecord import NativeRecord
from convert.adapters.solidworks.Core.TypedResolved.NativeRows import NativeRows
from convert.adapters.solidworks.Core.TypedResolved.RequireNative import RequireNative

# the outer entity starts at this distance after the marker of the point that owns it
KEntityGap = 35


# every sketch owns one decoded table and two candidates would leave its points ambiguous
def SketchNode(
    NodesValue: Sequence[ArchiveNode], Owner: NativeSketch | NativeFeature
) -> ArchiveNode:
    if Owner.native_offset is None or Owner.native_end is None:
        raise ValueError("the sketch owner has no native span")
    Matches = [
        NodeValue
        for NodeValue in NodesValue
        if NodeValue.EndOffset is not None
        and NodeValue.StartOffset is not None
        and Owner.native_offset <= NodeValue.StartOffset
        and NodeValue.EndOffset <= Owner.native_end
    ]
    if len(Matches) != 1:
        raise ValueError("the sketch owner has no single decoded point table")
    return Matches[0]


# both copies of a point use sketch coordinates in metres
def ReadMetres(PointValue: Mapping[str, object]) -> tuple[float, float]:
    Position = NativeRecord(PointValue.get("pos"))
    return RequireScalar(Position.get("x")), RequireScalar(Position.get("y"))


# a saved copy is only trusted when the earlier sketch still holds that point at the same position
def ReadPointOwner(
    Entity: ArchiveNode,
    Metres: tuple[float, float],
    Sketch: NativeSketch,
    Features: Sequence[NativeFeature],
    NodesValue: Sequence[ArchiveNode],
) -> tuple[int, int, int]:
    Wrapper = RequireNative(Entity.FieldsValue.get("f08"), "moSketchExtRef_w")
    Member = RequireNative(Wrapper.FieldsValue.get("f58"), "moCompSketchEntHandle_c")
    OwnerId = NativeRecord(Member.FieldsValue.get("ff0")).get("f00")
    Handle = RequireNative(Member.FieldsValue.get("f0f8"), "sgPointHandle")
    SlotIndex = LineIndex(Handle.FieldsValue, "idx", "f18", 0x777F)
    Label = Entity.FieldsValue.get("f28")
    Owners = [
        Feature
        for Feature in Features
        if Feature.object_id == OwnerId
        and Feature.native_stream == Sketch.native_stream
    ]
    if type(OwnerId) is not int or len(Owners) != 1 or not isinstance(Label, str):
        raise ValueError("the outer point names no single feature")
    Source = SketchNode(NodesValue, Owners[0])
    if Source.EndOffset is None or Source.EndOffset > Sketch.native_offset:
        raise ValueError("the outer point names a later sketch")
    TableRows = NativeRows(Source.FieldsValue.get("points"))
    if SlotIndex >= len(TableRows):
        raise ValueError("the outer point slot exceeds its source table")
    SourcePoint = NativeRecord(TableRows[SlotIndex].get("point"))
    if ReadMetres(SourcePoint) != Metres:
        raise ValueError("the outer point position disagrees with its source table")
    Target = SourcePoint.get("f0c")
    PointName, _, FeatureName = Label.partition("@")
    Prefix = PointName.rstrip("0123456789")
    if (
        type(Target) is not int
        or not Prefix
        or PointName != f"{Prefix}{Target}"
        or FeatureName != Owners[0].name
    ):
        raise ValueError("the outer point label disagrees with its source table")
    return OwnerId, SlotIndex, Target


# the byte scan mistakes class tags for line ends when an outer reference follows a point header
def BindOuterPoint(
    Marker: NativeMarker,
    Sketch: NativeSketch,
    Features: Sequence[NativeFeature],
    NodesValue: Sequence[ArchiveNode],
    TableRows: Sequence[Mapping[str, object]],
) -> NativeMarker:
    Points = [NativeRecord(RowValue.get("point")) for RowValue in TableRows]
    Matches = [
        (PointValue, Entity)
        for RowValue, PointValue in zip(TableRows, Points, strict=True)
        if RowValue.get("kind") == 1
        and isinstance(Entity := PointValue.get("ext"), ArchiveNode)
        and Entity.StartOffset == Marker.offset + KEntityGap
    ]
    if len(Matches) != 1:
        return Marker
    PointValue, Entity = Matches[0]
    if (
        Marker.object_index is None
        or PointValue.get("f0c") != Marker.object_index
        or sum(Other.get("f0c") == Marker.object_index for Other in Points) != 1
    ):
        return Marker
    try:
        Metres = ReadMetres(PointValue)
        Owner = ReadPointOwner(
            RequireNative(Entity, "sgExtEnt_c"), Metres, Sketch, Features, NodesValue
        )
    except (TypeError, ValueError):
        return Marker
    IsOrigin = any(
        Feature.object_id == Owner[0]
        and Feature.native_stream == Sketch.native_stream
        and Feature.class_name == "moOriginProfileFeature_c"
        for Feature in Features
    )
    return Replace(
        Marker,
        ProxyMetres=Metres,
        ProxyOwner=Owner,
        construction=Marker.construction or IsOrigin,
    )
