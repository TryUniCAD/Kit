from convert.Formats.Fusion.DocumentCodec.Vocabulary.NativeSchema import NativeSchema
from convert.Formats.Fusion.EntityCodec.Model.EntityGroup import EntityGroup
from convert.Formats.Fusion.EntityCodec.Model.ValueTypes import KEntityValue
from convert.Formats.Fusion.SegmentCodec.Metadata.MetaSegment import MetaSegment


# saved scale names require the exact measured class profile rather than an unqualified identifier alias
def CheckSavedScale(
    Metadata: MetaSegment,
    Schema: NativeSchema,
    Groups: tuple[EntityGroup[KEntityValue], ...],
) -> None:
    if Schema.NameValue != "DcScaleFeature":
        return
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
        or any(Group.Opaque is not None for Group in Groups)
    ):
        raise ValueError("Unqualified saved Fusion Scale class profile")
