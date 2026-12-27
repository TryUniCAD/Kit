from collections.abc import Mapping
from dataclasses import replace as Replace
from functools import partial as PartialValue

from convert.adapters.solidworks.Archive.Bodies.BodyUnsupported import BodyUnsupported
from convert.adapters.solidworks.Archive.Maps.FindClass import FindClass
from convert.adapters.solidworks.Archive.Maps.FindObject import FindObject
from convert.adapters.solidworks.Archive.Objects.ArchiveNode import ArchiveNode
from convert.adapters.solidworks.Archive.Objects.RuntimeClass import RuntimeClass
from convert.adapters.solidworks.Archive.Reading.GraphReader import GraphReader
from convert.adapters.solidworks.Archive.Tags.ReadTag import ReadTag
from convert.adapters.solidworks.Container.Container import SldprtArchive
from convert.adapters.solidworks.Core.Native import NativeModel
from convert.adapters.solidworks.Core.TypedResolved.FindCandidates import FindCandidates
from convert.adapters.solidworks.Core.TypedResolved.NativeNodeId import NativeNodeId
from convert.adapters.solidworks.Core.TypedResolved.NativeRecord import NativeRecord
from convert.adapters.solidworks.Core.TypedResolved.NativeRows import NativeRows
from convert.adapters.solidworks.Core.TypedResolved.ReadNativeLink import ReadNativeLink
from convert.adapters.solidworks.Core.TypedResolved.RequireNative import RequireNative


# profile dependency must follow the retained concept list rather than the preceding sketch in history
def ReadParents(NodeValue: ArchiveNode) -> tuple[ArchiveNode, ...]:
    RecordValue = NativeRecord(NodeValue.FieldsValue.get("f60"))
    ListValue = NativeRecord(RecordValue.get("list"))
    ItemsValue = NativeRows(ListValue.get("items"))
    if type(ListValue.get("n")) is not int or ListValue["n"] != len(ItemsValue):
        raise ValueError("typed feature parent collection is incomplete")
    ParentsValue = tuple(RequireNative(ItemValue.get("o")) for ItemValue in ItemsValue)
    NativeIds = tuple(NativeNodeId(ParentValue) for ParentValue in ParentsValue)
    if len(set(NativeIds)) != len(NativeIds):
        raise ValueError("typed feature parent identities are duplicated")
    return ParentsValue


# archive slots must resolve to the same earlier named roots as the public feature timeline
def ObserveAliasMut(
    Candidates: Mapping[int, tuple[int, tuple[int, ...]]],
    FeatureIds: Mapping[int, int],
    Parents: dict[int, tuple[int, ...]],
    Reader: GraphReader,
    NodeValue: ArchiveNode,
) -> None:
    Offset = Reader.Cursor.OffsetValue
    if Reader.NestingDepth != 1 or Offset not in Candidates:
        return
    Owner, Slots = Candidates[Offset]
    TagValue, _ = ReadTag(Reader.Cursor.BytesValue, Offset)
    if (
        not isinstance(NodeValue.ClassValue, RuntimeClass)
        or NodeValue.ClassValue.SchemaValue != 1
        or TagValue.KindValue != "ClassRef"
        or TagValue.IndexValue is None
        or FindClass(Reader.MapValue, TagValue.IndexValue)
        != RuntimeClass("moNodeName_c", 1)
    ):
        return
    Inputs: list[int] = []
    for SlotValue in Slots:
        Parent = FindObject(Reader.MapValue, SlotValue)
        if not isinstance(Parent, ArchiveNode) or Parent.EndOffset is None:
            return
        NameValue = Parent.FieldsValue.get("f18")
        if not isinstance(NameValue, ArchiveNode) or NameValue.StartOffset is None:
            return
        Input = FeatureIds.get(NameValue.StartOffset)
        if (
            Input is None
            or Input != Parent.FieldsValue.get("f08")
            or NameValue.StartOffset >= Offset
        ):
            return
        Inputs.append(Input)
    if len(set(Inputs)) == len(Inputs):
        Parents[Owner] = tuple(Inputs)


# fallback timeline readers need authored dependencies alongside topology ownership
def WithParents(Model: NativeModel, Archive: SldprtArchive) -> NativeModel:
    FeatureIds, Candidates = FindCandidates(Model)
    if not Candidates:
        return Model
    Parents: dict[int, tuple[int, ...]] = {}
    try:
        _ = ReadNativeLink(
            Archive,
            Model.active_configuration_id,
            ReadSource=None,
            ObserveBody=PartialValue(ObserveAliasMut, Candidates, FeatureIds, Parents),
        )
    except BodyUnsupported:
        pass
    except (KeyError, TypeError, ValueError):
        return Model
    if not Parents:
        return Model
    return Replace(
        Model,
        features=tuple(
            (
                Replace(Feature, ConceptParents=Parents[Feature.object_id])
                if Feature.object_id in Parents
                else Feature
            )
            for Feature in Model.features
        ),
    )
