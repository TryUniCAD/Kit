from convert.Formats.Fusion.DocumentCodec.Vocabulary.NativeSchema import NativeSchema
from convert.Formats.Fusion.EntityCodec.Model.EntityGroup import EntityGroup
from convert.Formats.Fusion.EntityCodec.Model.ValueTypes import KEntityValue
from convert.Formats.Fusion.SegmentCodec.Metadata.MetaSegment import MetaSegment


# tracking labels require exact declared inheritance and typed fields before graph ownership can be inspected
def ReadSavedClass(
    Metadata: MetaSegment,
    Catalog: dict[str, NativeSchema],
    Groups: tuple[EntityGroup[KEntityValue], ...],
) -> NativeSchema | None:
    for Group in Groups:
        Schema = Catalog.get(Group.ClassGuid.upper())
        if Schema is None or Schema.NameValue not in (
            "TrackedEntity",
            "TrackedElement",
            "TrackedNsEntity",
            "TrackedOccurrence",
        ):
            continue
        Declared = tuple(
            Entry
            for Entry in Metadata.Classes
            if Entry.ClassGuid.upper() == Schema.Value.ClassGuid.upper()
        )
        if (
            len(Declared) != 1
            or Declared[0].SchemaVersion != Schema.Value.SchemaVersion
            or Declared[0].BaseGuid.upper() != Schema.Value.BaseGuid.upper()
            or Declared[0].ClassSpace != Schema.ClassSpace
            or Group.Opaque is not None
            or {Field.FieldName for Field in Group.Fields}
            != {Field.FieldName for Field in Schema.Value.Members if Field.IsSaved}
        ):
            raise ValueError("Unqualified saved Fusion tracking class profile")
    return Catalog.get(Groups[0].ClassGuid.upper())
