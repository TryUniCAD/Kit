from collections.abc import Mapping
from dataclasses import replace as Replace
from functools import partial as PartialValue

from convert.adapters.solidworks.Archive.Bodies.BodyUnsupported import BodyUnsupported
from convert.adapters.solidworks.Archive.Counts.ReadCount import ReadCount
from convert.adapters.solidworks.Archive.Maps.FindClass import FindClass
from convert.adapters.solidworks.Archive.Maps.FindObject import FindObject
from convert.adapters.solidworks.Archive.Objects.ArchiveNode import ArchiveNode
from convert.adapters.solidworks.Archive.Objects.RuntimeClass import RuntimeClass
from convert.adapters.solidworks.Archive.Reading.BinaryReader import BinaryReader
from convert.adapters.solidworks.Archive.Reading.GraphReader import GraphReader
from convert.adapters.solidworks.Archive.Reading.ReadNativeText import ReadTextMut
from convert.adapters.solidworks.Archive.Tags.ReadTag import ReadTag
from convert.adapters.solidworks.Container.Container import SldprtArchive
from convert.adapters.solidworks.Core.Native import NativeModel, NativeOperation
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


# the common concept list can refer to earlier feature roots without reopening their bodies
def ReadAliasesMut(Cursor: BinaryReader) -> tuple[int, ...]:
    Count, Cursor.OffsetValue = ReadCount(
        Cursor.BytesValue, Cursor.OffsetValue, LimitValue=Cursor.LimitValue
    )
    if Count > (Cursor.GetRemaining() - 4) // 2:
        raise ValueError("truncated concept reference list")
    Slots: list[int] = []
    for _ in range(Count):
        TagValue, Cursor.OffsetValue = ReadTag(
            Cursor.BytesValue, Cursor.OffsetValue, LimitValue=Cursor.LimitValue
        )
        if TagValue.KindValue != "ObjectRef" or TagValue.IndexValue is None:
            raise ValueError("concept reference is not an existing object alias")
        Slots.append(TagValue.IndexValue)
    _ = Cursor.TakeBytes(4)
    return tuple(Slots)


# the shared prefix precedes feature specific fields that may lack a typed body reader
def ReadParentSlots(DataValue: bytes, NameEnd: int) -> tuple[int, ...]:
    Cursor = BinaryReader(DataValue, NameEnd)
    _ = Cursor.TakeBytes(16)
    _ = ReadTextMut(Cursor)
    if Cursor.ReadUnsigned(4):
        _ = ReadAliasesMut(Cursor)
    TagValue, Cursor.OffsetValue = ReadTag(DataValue, Cursor.OffsetValue)
    if TagValue.KindValue not in {"Null", "ObjectRef"}:
        return ()
    return ReadAliasesMut(Cursor)


# archive slots must resolve to the same earlier named roots as the public feature timeline
def KeepConceptMut(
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


# surface operation records do not identify their profiles by timeline proximity
def BindSurfParents(
    Operation: NativeOperation,
    Parents: Mapping[int, tuple[int, ...]],
    SketchIds: set[int],
) -> NativeOperation:
    Inputs = Parents.get(Operation.object_id)
    if Operation.kind != "surface" or Inputs is None:
        return Operation
    Sketches = [Parent for Parent in Inputs if Parent in SketchIds]
    return Replace(
        Operation,
        dependencies=Inputs,
        profile_id=Sketches[0] if len(Sketches) == 1 else None,
    )


# alias resolution needs stable feature identities at verified archive offsets
def ParentRows(
    Model: NativeModel, SpecializedIds: set[int]
) -> tuple[dict[int, int], dict[int, tuple[int, tuple[int, ...]]]]:
    Names = {ItemValue.offset: ItemValue for ItemValue in Model.names}
    FeatureIds: dict[int, int] = {}
    Candidates: dict[int, tuple[int, tuple[int, ...]]] = {}
    for Feature in Model.features:
        Offset = Feature.native_offset
        NameValue = Names.get(Offset) if Offset is not None else None
        if (
            Offset is None
            or NameValue is None
            or NameValue.object_id != Feature.object_id
        ):
            continue
        FeatureIds[Offset] = Feature.object_id
        if Feature.object_id in SpecializedIds:
            continue
        try:
            Slots = ReadParentSlots(Feature.data, NameValue.text_end - Offset)
        except ValueError:
            continue
        if Slots:
            Candidates[Offset] = (Feature.object_id, Slots)
    return FeatureIds, Candidates


# timeline readers need authored dependencies alongside topology ownership
def WithParents(Model: NativeModel, Archive: SldprtArchive) -> NativeModel:
    SketchIds = {Sketch.object_id for Sketch in Model.sketches}
    SpecializedIds = {
        Operation.object_id
        for Operation in Model.operations
        if Operation.kind != "surface"
    }
    SpecializedIds.update(SketchIds)
    SpecializedIds.update(Plane.object_id for Plane in Model.planes)
    FeatureIds, Candidates = ParentRows(Model, SpecializedIds)
    if not Candidates:
        return Model
    Parents: dict[int, tuple[int, ...]] = {}
    try:
        _ = ReadNativeLink(
            Archive,
            Model.active_configuration_id,
            ReadSource=None,
            ObserveBody=PartialValue(KeepConceptMut, Candidates, FeatureIds, Parents),
        )
    except BodyUnsupported:
        pass
    except (KeyError, TypeError, ValueError):
        return Model
    if not Parents:
        return Model
    return Replace(
        Model,
        operations=tuple(
            BindSurfParents(Operation, Parents, SketchIds)
            for Operation in Model.operations
        ),
        features=tuple(
            (
                Replace(Feature, ConceptParents=Parents[Feature.object_id])
                if Feature.object_id in Parents
                else Feature
            )
            for Feature in Model.features
        ),
    )
