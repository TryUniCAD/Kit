from dataclasses import replace as ReplaceValue

from convert.adapters.solidworks.Archive.Objects.ArchiveNode import ArchiveNode
from convert.adapters.solidworks.Archive.Objects.RuntimeClass import RuntimeClass
from convert.adapters.solidworks.Core.Native import NativeFeature
from convert.adapters.solidworks.Core.TypedResolved.NativeLink import NativeLink


# the unmatched keyword row needs the actual empty configuration owner before it is metadata
def BindEmptyMaster(
    Features: tuple[NativeFeature, ...], LinkValue: NativeLink
) -> tuple[NativeFeature, ...]:
    PartValue = LinkValue.ConfigValue.RootValue
    Master = PartValue.FieldsValue.get("f1018")
    if (
        PartValue.ClassValue.NameValue != "moPart_c"
        or PartValue.FieldsValue.get("f1014") != 1
        or not isinstance(Master, ArchiveNode)
        or Master.ClassValue != RuntimeClass("moSheetMetalMaster_c", 1)
        or Master.IndexValue is not None
        or Master.FieldsValue.get("n370") != 0
        or Master.FieldsValue.get("f358") != []
        or Master.StartOffset is None
        or Master.EndOffset is None
        or PartValue.EndOffset is None
        or not 0 <= Master.StartOffset < Master.EndOffset <= PartValue.EndOffset
        or any(
            RootValue is not None
            and RootValue.ClassValue.NameValue == Master.ClassValue.NameValue
            for RootValue in LinkValue.ResolvedValue.RootsValue
        )
    ):
        return Features
    Matches = tuple(
        Feature
        for Feature in Features
        if Feature.object_id == -1
        and Feature.name == "Sheet-Metal Master -1"
        and Feature.kind == "Sheet-Metal Master"
        and Feature.xml_tag == "Feature"
        and Feature.properties == {"id": "-1", "Name": "", "Type": "Sheet-Metal Master"}
        and Feature.native_offset is None
        and Feature.native_end is None
        and not (Feature.class_name or Feature.dimensions or Feature.data)
    )
    if len(Matches) != 1:
        return Features
    (Entry,) = Matches
    Bound = ReplaceValue(
        Entry,
        class_name=Master.ClassValue.NameValue,
        native_stream=LinkValue.ConfigName,
        native_offset=Master.StartOffset,
        native_end=Master.EndOffset,
        EmptySheetMetalMaster=True,
    )
    return tuple(Bound if Feature is Entry else Feature for Feature in Features)
