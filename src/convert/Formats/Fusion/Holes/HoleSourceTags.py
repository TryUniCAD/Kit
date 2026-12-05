from convert.adapters.Fusion.Native.Graph.GraphChecks import ResolveField, RequireFields
from convert.adapters.Fusion.Native.Graph.GraphValues import (
    MappingItems,
    ObjectFields,
    SeriesItems,
)
from convert.adapters.Fusion.Native.Graph.IntegerValue import IntegerValue
from convert.adapters.Fusion.Native.Graph.NativeGraph import NativeGraph
from convert.Formats.Fusion.BrepCodec.Journal.Planar.FaceBoundary import FaceBoundary
from convert.Formats.Fusion.BrepCodec.Models.FeatureTag import FeatureTag
from convert.Formats.Fusion.EntityCodec.Model.ValuePair import ValuePair
from convert.Formats.Fusion.Holes.HoleIntentProof import HoleIntentProof
from convert.Formats.Fusion.Holes.HoleOwnerTags import HoleOwnerTags
from convert.Formats.Fusion.SegmentCodec.Features.Model.LocalRef import LocalRef


# naming tags must retain reciprocal feature allocation body progenitor and directed face ownership within the exact historical source component
def HoleSourceTags(
    Graph: NativeGraph, Proof: HoleIntentProof, Faces: tuple[FaceBoundary, ...]
) -> tuple[FeatureTag, dict[FeatureTag, int]]:
    BodyTag = HoleOwnerTags(Proof.Table, Proof.BodySlot)
    if (
        not BodyTag.PrimaryId.isascii()
        or not BodyTag.PrimaryId.isdecimal()
        or str(int(BodyTag.PrimaryId)) != BodyTag.PrimaryId
        or BodyTag.OperationIds
        or BodyTag.ApproachId != 0
    ):
        raise ValueError("Hole source body has an unsupported naming tag")
    Operation = int(BodyTag.PrimaryId)
    Manager = ResolveField(
        Graph, Proof.Context.Fragment, "rFeatureIdManager", "DcFeatureIdManager"
    )
    RequireFields(
        Manager, {"rOwnerFragment": LocalRef(Proof.Context.Fragment.ObjectId)}
    )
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
        or dict(Forward).get(Operation) != Proof.Context.Extrude.ObjectId
    ):
        raise ValueError(
            "Hole source operation maps do not reciprocally identify the predecessor"
        )
    Table = ResolveField(
        Graph, Proof.Context.Extrude, "rProgenitorTable", "ProgenitorTable"
    )
    Entries = SeriesItems(Table.Fields["ProgenitorTagVec"])
    if any(not isinstance(Value, ValuePair) for Value in Entries):
        raise ValueError("Hole source progenitor table has untyped entries")
    Progenitors = tuple(
        (Graph.Resolve(Value.First), IntegerValue(Value.Second))
        for Value in Entries
        if isinstance(Value, ValuePair)
        and Graph.Resolve(Value.First).ClassName == "BodyProgenitor"
    )
    if len(Progenitors) != 1:
        raise ValueError("Hole source requires one body progenitor")
    Progenitor, Secondary = Progenitors[0]
    Occurrences = MappingItems(Progenitor.Fields["featureTagOccMap"])
    if (
        Progenitor.Fields["bodyUuid"] != Proof.Context.DcBody.Fields["bodyUuid"]
        or Secondary != BodyTag.SecondaryId
        or len(Occurrences) != 1
        or ObjectFields(Occurrences[0].First)["operationId"] != Operation
    ):
        raise ValueError("Hole selected body progenitor differs from its owned tag")
    FaceTags: dict[FeatureTag, int] = {}
    for FaceValue in Faces:
        TagValue = HoleOwnerTags(Proof.Table, FaceValue.FaceRef)
        if (
            TagValue.OperationIds != (Operation,)
            or TagValue.SecondaryId != 0
            or TagValue.ApproachId != 0
            or TagValue in FaceTags
        ):
            raise ValueError(
                "Hole source face naming ownership is unsupported or ambiguous"
            )
        FaceTags[TagValue] = FaceValue.FaceRef
    return BodyTag, FaceTags
