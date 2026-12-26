from collections.abc import Mapping
from dataclasses import replace as Replace
from functools import partial as PartialValue

from convert.adapters.solidworks.Archive.Bodies.BodyUnsupported import BodyUnsupported
from convert.adapters.solidworks.Archive.Bodies.Layouts.Resolved.Saved.Solids.EdgeIds import (
    KSingleEdges,
)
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
from convert.adapters.solidworks.Core.TypedResolved.ReadNativeLink import (
    ReadNativeLink,
    SavedNodes,
)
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
def ReadAliasList(Cursor: BinaryReader) -> tuple[int, ...]:
    Count, Cursor.OffsetValue = ReadCount(
        Cursor.BytesValue, Cursor.OffsetValue, LimitValue=Cursor.LimitValue
    )
    if Count > (Cursor.GetRemaining() - 4) // 2:
        raise ValueError("truncated concept reference list")
    Slots = []
    for _ in range(Count):
        TagValue, Cursor.OffsetValue = ReadTag(
            Cursor.BytesValue, Cursor.OffsetValue, LimitValue=Cursor.LimitValue
        )
        if TagValue.KindValue != "ObjectRef" or TagValue.IndexValue is None:
            raise ValueError("concept reference is not an existing object alias")
        Slots.append(TagValue.IndexValue)
    Cursor.TakeBytes(4)
    return tuple(Slots)


# the shared prefix precedes feature specific fields that may lack a typed body reader
def ReadParentSlots(DataValue: bytes, NameEnd: int) -> tuple[int, ...]:
    Cursor = BinaryReader(DataValue, NameEnd)
    Cursor.TakeBytes(16)
    ReadTextMut(Cursor)
    if Cursor.ReadUnsigned(4):
        ReadAliasList(Cursor)
    TagValue, Cursor.OffsetValue = ReadTag(DataValue, Cursor.OffsetValue)
    if TagValue.KindValue not in {"Null", "ObjectRef"}:
        return ()
    return ReadAliasList(Cursor)


# an entity owner includes its creation stamp because topology IDs can be reused
def EntityOwner(Record: object) -> tuple[int, int]:
    Link = RequireNative(NativeRecord(Record).get("f10"), "moFR_c")
    Identity = NativeRecord(Link.FieldsValue.get("f10"))
    Owner, Stamp = Identity.get("f00"), Identity.get("f08")
    if type(Owner) is not int or type(Stamp) is not int or Owner <= 0 or Stamp <= 0:
        raise ValueError("sheet entity has no persistent owner identity")
    return Owner, Stamp


# a selected boundary edge must agree with the derived edge's source ordinal
def BoundaryIdentity(Node: ArchiveNode) -> tuple[int, int, str, int] | None:
    ClassValue = Node.ClassValue
    Ordinal = Node.FieldsValue.get("f38")
    if (
        not isinstance(ClassValue, RuntimeClass)
        or ClassValue.NameValue not in KSingleEdges
        or type(Ordinal) is not int
    ):
        return None
    Owner, Stamp = EntityOwner(Node.FieldsValue.get("f10"))
    return Owner, Stamp, ClassValue.NameValue, Ordinal


# only boundary edges reused by the consumer add construction dependencies to a sheet selection
def SheetBoundarySources(Reader: GraphReader, End: int, Owner: int) -> tuple[int, ...]:
    Wrappers = tuple(SavedNodes(Reader, End, "moConstSurfRef_w"))
    if not Wrappers:
        return ()
    Derived: set[tuple[int, int, str, int]] = set()
    for Edge in SavedNodes(Reader, End, "moDerivedEdgeIdRep_c"):
        try:
            if EntityOwner(Edge.FieldsValue.get("f10"))[0] != Owner:
                continue
            Source = RequireNative(NativeRecord(Edge.FieldsValue.get("f38")).get("f08"))
            Identity = BoundaryIdentity(Source)
            if Identity is not None:
                Derived.add(Identity)
        except ValueError:
            continue
    if not Derived:
        return ()
    Sources: dict[int, None] = {}
    for Wrapper in Wrappers:
        try:
            Sheet = RequireNative(Wrapper.FieldsValue.get("f58"), "moCompSurfaceBody_c")
            Face = RequireNative(Sheet.FieldsValue.get("f0"), "moFaceRef_c")
            for Entry in NativeRows(Face.FieldsValue.get("f10")):
                Entity = Entry.get("f08")
                if Entity is None:
                    continue
                Identity = BoundaryIdentity(RequireNative(Entity))
                if Identity is not None and Identity in Derived:
                    Sources[Identity[0]] = None
        except ValueError:
            continue
    return tuple(Sources)


# archive slots must resolve to the same earlier named roots as the public feature timeline
def ObserveConcept(
    Candidates: Mapping[int, tuple[int, int, tuple[int, ...]]],
    FeatureIds: Mapping[int, int],
    Parents: dict[int, tuple[int, ...]],
    BoundarySources: dict[int, tuple[int, ...]],
    Reader: GraphReader,
    NodeValue: ArchiveNode,
) -> None:
    Offset = Reader.Cursor.OffsetValue
    if Reader.NestingDepth != 1 or Offset not in Candidates:
        return
    Owner, End, Slots = Candidates[Offset]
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
    if End > Offset:
        Sources = tuple(
            Source
            for Source in SheetBoundarySources(Reader, End, Owner)
            if Source in Parents
        )
        if Sources:
            BoundarySources[Owner] = Sources
    if not Slots:
        return
    Inputs = []
    for Slot in Slots:
        Parent = FindObject(Reader.MapValue, Slot)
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
def WithSurfaceParents(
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


# timeline readers need authored dependencies alongside topology ownership
def WithConceptParents(Model: NativeModel, Archive: SldprtArchive) -> NativeModel:
    SketchIds = {Sketch.object_id for Sketch in Model.sketches}
    SpecializedIds = {
        Operation.object_id
        for Operation in Model.operations
        if Operation.kind != "surface"
    }
    SpecializedIds.update(SketchIds)
    SpecializedIds.update(Plane.object_id for Plane in Model.planes)
    SurfaceIds = {
        Operation.object_id
        for Operation in Model.operations
        if Operation.kind == "surface"
    }
    OrdinaryIds = SpecializedIds - SurfaceIds
    HasSheetRefs = any(b"moConstSurfRef_w" in Record.data for Record in Archive.records)
    Names = {Name.offset: Name for Name in Model.names}
    FeatureIds: dict[int, int] = {}
    Candidates: dict[int, tuple[int, int, tuple[int, ...]]] = {}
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
        if Feature.object_id in OrdinaryIds:
            continue
        try:
            Slots = ReadParentSlots(Feature.data, NameValue.text_end - Offset)
        except ValueError:
            Slots = ()
        End = (
            Offset + len(Feature.data)
            if HasSheetRefs and Feature.object_id not in SpecializedIds
            else Offset
        )
        if Slots or End > Offset:
            Candidates[Offset] = (Feature.object_id, End, Slots)
    if not Candidates:
        return Model
    Parents: dict[int, tuple[int, ...]] = {}
    BoundarySources: dict[int, tuple[int, ...]] = {}
    try:
        ReadNativeLink(
            Archive,
            Model.active_configuration_id,
            ReadSource=None,
            ObserveBody=PartialValue(
                ObserveConcept, Candidates, FeatureIds, Parents, BoundarySources
            ),
        )
    except BodyUnsupported:
        pass
    except (KeyError, TypeError, ValueError):
        return Model
    SketchSupports = {
        Sketch.object_id: (
            Sketch.support_plane_id if Sketch.FaceOwner is None else Sketch.FaceOwner
        )
        for Sketch in Model.sketches
    }
    for Owner, Sources in BoundarySources.items():
        Inputs = list(Parents.get(Owner, ()))
        for Source in Sources:
            for Profile in Parents.get(Source, ()):
                if Profile in SketchSupports:
                    Inputs.extend((Profile, SketchSupports[Profile]))
        if Inputs:
            Parents[Owner] = tuple(dict.fromkeys(Inputs))
    if not Parents.keys() - SpecializedIds:
        return Model
    return Replace(
        Model,
        operations=tuple(
            WithSurfaceParents(Operation, Parents, SketchIds)
            for Operation in Model.operations
        ),
        features=tuple(
            (
                Replace(Feature, ConceptParents=Parents[Feature.object_id])
                if Feature.object_id in Parents
                and Feature.object_id not in SpecializedIds
                else Feature
            )
            for Feature in Model.features
        ),
    )
