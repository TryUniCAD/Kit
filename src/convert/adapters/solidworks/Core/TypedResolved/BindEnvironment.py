from collections.abc import Mapping
from dataclasses import replace as ReplaceValue

from convert.adapters.solidworks.Archive.Config.Scene.SceneTypes import (
    KEnvFolderClass,
    KNodeNameClass,
)
from convert.adapters.solidworks.Archive.Objects.ArchiveNode import ArchiveNode
from convert.adapters.solidworks.Core.Native import DecodeNotices, NativeModel
from convert.adapters.solidworks.Core.TypedResolved.NativeLink import NativeLink
from convert.adapters.solidworks.Core.TypedResolved.NativeNodeId import NativeNodeId
from convert.adapters.solidworks.Core.TypedResolved.ReadNativeName import ReadNativeName


# the resolved reference has no body so only its exact configuration owner can supply provenance
def BindEnvironment(
    Model: NativeModel, LinkValue: NativeLink, Roots: Mapping[int, ArchiveNode]
) -> NativeModel:
    PartValue = LinkValue.ConfigValue.RootValue
    Folder = PartValue.FieldsValue.get("f1e0")
    if not isinstance(Folder, ArchiveNode) or Folder.ClassValue != KEnvFolderClass:
        return Model
    NameNode = Folder.FieldsValue.get("f18")
    if (
        not isinstance(NameNode, ArchiveNode)
        or NameNode.ClassValue != KNodeNameClass
        or Folder.IndexValue is None
        or Folder.IndexValue >= LinkValue.ResolvedValue.MapBase
        or Folder.StartOffset is None
        or Folder.EndOffset is None
        or NameNode.StartOffset is None
        or NameNode.EndOffset is None
        or PartValue.EndOffset is None
        or not 0
        <= Folder.StartOffset
        < NameNode.StartOffset
        < NameNode.EndOffset
        <= Folder.EndOffset
        <= PartValue.EndOffset
    ):
        return Model
    try:
        NativeId = NativeNodeId(Folder)
        NameValue = ReadNativeName(Folder)
    except ValueError:
        return Model
    if Roots.get(NativeId) is not Folder:
        return Model
    Matches = tuple(
        Feature for Feature in Model.features if Feature.object_id == NativeId
    )
    if len(Matches) != 1:
        return Model
    (Entry,) = Matches
    if (
        Entry.xml_tag != "Feature"
        or Entry.kind != Folder.ClassValue.NameValue
        or Entry.name != NameValue
        or Entry.native_offset is not None
        or Entry.native_end is not None
        or Entry.native_stream != LinkValue.StreamName
        or Entry.class_name
        or Entry.dimensions
        or Entry.data
    ):
        return Model
    Previous = DecodeNotices(Model.features, (), ())
    if any(Message not in Model.diagnostics for Message in Previous):
        return Model
    Bound = ReplaceValue(
        Entry,
        class_name=Entry.kind,
        native_stream=LinkValue.ConfigName,
        native_offset=Folder.StartOffset,
        native_end=Folder.EndOffset,
    )
    Features = tuple(
        Bound if Feature is Entry else Feature for Feature in Model.features
    )
    Remaining = DecodeNotices(Features, (), ())
    Diagnostics = tuple(
        Notice
        for Message in Model.diagnostics
        for Notice in (Remaining if Message in Previous else (Message,))
    )
    return ReplaceValue(Model, features=Features, diagnostics=Diagnostics)
