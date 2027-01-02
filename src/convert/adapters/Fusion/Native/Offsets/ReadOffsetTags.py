from convert.adapters.Fusion.Native.Graph.ExtrudeContext import ExtrudeContext
from convert.adapters.Fusion.Native.Graph.GraphChecks import RequireFields, ResolveField
from convert.adapters.Fusion.Native.Graph.GraphValues import (
    MappingItems,
    ObjectFields,
    SeriesItems,
)
from convert.adapters.Fusion.Native.Graph.IntegerValue import IntegerValue
from convert.adapters.Fusion.Native.Graph.NativeGraph import NativeGraph
from convert.Formats.Fusion.BrepCodec.Journal.Planar.LiveTable import LiveTable
from convert.Formats.Fusion.BrepCodec.Journal.Planar.FaceBoundary import FaceBoundary
from convert.Formats.Fusion.BrepCodec.Models.FeatureTag import FeatureTag
from convert.Formats.Fusion.EntityCodec.Model.ValuePair import ValuePair
from convert.Formats.Fusion.Holes.HoleOwnerTags import HoleOwnerTags
from convert.Formats.Fusion.SegmentCodec.Features.Model.LocalRef import LocalRef


# source naming domains require reciprocal operation allocation and exact source body progenitor ownership
def ReadOffsetTags(
    Graph: NativeGraph,
    Context: ExtrudeContext,
    Table: LiveTable,
    BodySlot: int,
    Faces: tuple[FaceBoundary, ...],
) -> dict[FeatureTag, int]:
    BodyTag = HoleOwnerTags(Table, BodySlot)
    if (
        not BodyTag.PrimaryId.isascii()
        or not BodyTag.PrimaryId.isdecimal()
        or str(int(BodyTag.PrimaryId)) != BodyTag.PrimaryId
        or BodyTag.OperationIds
        or BodyTag.ApproachId != 0
    ):
        raise ValueError("Offset source body naming domain is unsupported")
    Operation = int(BodyTag.PrimaryId)
    Manager = ResolveField(
        Graph, Context.Fragment, "rFeatureIdManager", "DcFeatureIdManager"
    )
    RequireFields(Manager, {"rOwnerFragment": LocalRef(Context.Fragment.ObjectId)})
    Forward = tuple(
        (IntegerValue(Value.First), IntegerValue(Value.Second))
        for Value in MappingItems(Manager.Fields["featureIdMap"])
    )
    Reverse = tuple(
        (IntegerValue(Entry), IntegerValue(Value.First))
        for Value in MappingItems(Manager.Fields["enetityIdMap"])
        for Entry in SeriesItems(Value.Second)
    )
    if (
        len(dict(Forward)) != len(Forward)
        or len(dict(Reverse)) != len(Reverse)
        or dict(Forward) != dict(Reverse)
        or dict(Forward).get(Operation) != Context.Extrude.ObjectId
    ):
        raise ValueError("Offset source operation maps do not identify its predecessor")
    CheckOffsetTag(Graph, Context, BodyTag, Operation)
    Result: dict[FeatureTag, int] = {}
    for Boundary in Faces:
        TagValue = HoleOwnerTags(Table, Boundary.FaceRef)
        if (
            TagValue.OperationIds != (Operation,)
            or TagValue.SecondaryId != 0
            or TagValue.ApproachId != 0
            or TagValue in Result
        ):
            raise ValueError("Offset source face naming ownership is ambiguous")
        Result[TagValue] = Boundary.FaceRef
    return Result


# each physical naming allocation must remain attached to its exact body and feature operation
def CheckOffsetTag(
    Graph: NativeGraph, Context: ExtrudeContext, BodyTag: FeatureTag, Operation: int
) -> None:
    Table = ResolveField(Graph, Context.Extrude, "rProgenitorTable", "ProgenitorTable")
    Entries = SeriesItems(Table.Fields["ProgenitorTagVec"])
    if any(not isinstance(Value, ValuePair) for Value in Entries):
        raise ValueError("Offset source progenitor table has untyped entries")
    Sources = tuple(
        (Graph.Resolve(Value.First), IntegerValue(Value.Second))
        for Value in Entries
        if isinstance(Value, ValuePair)
        and Graph.Resolve(Value.First).ClassName == "BodyProgenitor"
    )
    if len(Sources) != 1:
        raise ValueError("Offset source requires one body progenitor")
    Progenitor, Secondary = Sources[0]
    Occurrences = MappingItems(Progenitor.Fields["featureTagOccMap"])
    if (
        Progenitor.Fields["bodyUuid"] != Context.DcBody.Fields["bodyUuid"]
        or Secondary != BodyTag.SecondaryId
        or len(Occurrences) != 1
        or ObjectFields(Occurrences[0].First)["operationId"] != Operation
    ):
        raise ValueError("Offset source body progenitor differs from its owned tag")
