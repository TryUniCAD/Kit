from dataclasses import dataclass as MakeDataClass
from collections.abc import Mapping

from convert.Formats.Fusion.DocumentCodec.Model.DocumentModel import DocumentModel
from convert.Formats.Fusion.EntityCodec.Model.OptionalValue import OptionalValue
from convert.Formats.Fusion.EntityCodec.Model.ValueObject import ValueObject
from convert.Formats.Fusion.EntityCodec.Model.ValueSeries import ValueSeries
from convert.Formats.Fusion.EntityCodec.Model.ValueTypes import KEntityValue
from convert.Formats.Fusion.SegmentCodec.Features.Model.LocalRef import LocalRef

# these public format identities delimit the measured move operand and control grammar
KMoveClasses = {
    "64E40C8E-E564-469C-8690-5C4E77C1B02C": ("DcMoveFeature", "Fusion", 0),
    "84E6245F-1CDC-4FB8-8048-163A85FAD3F0": ("DcMoveMatrix", "Fusion", 3),
    "2CA5A1CD-C99B-4C9B-91AF-57989148E841": ("ModelDataRef", "Fusion", 1),
    "9716F783-676D-42E0-93F9-EBF273E7C035": ("DRBody", "Fusion", 1),
    "D26351F0-5940-4D23-AA20-2C35475A6D9E": ("DcBody", "Fusion", 2),
    "D3937028-C20C-4E65-B010-94AD418A5C20": ("Body", "Body", 19),
    "E03784ED-5E19-4E14-B9F2-3B07017018CD": ("FusionComponent", "Fusion", 23),
    "D91D429C-1BB5-4640-B49F-69AF14F463E9": ("DcDoubleParameter", "Fusion", 0),
    "7A6A3D31-BE74-4E19-9115-20642944C2E4": ("Parameter", "CommonData", 10),
    "5FBE538E-139B-46D4-BCAF-CC796D1E1F78": ("DcStatus", "Fusion", 0),
}


# typed move records retain their native identities while exposing only fully consumed fields
@MakeDataClass(frozen=True, slots=True)
class MoveRecord:
    ObjectId: int
    ClassName: str
    Fields: Mapping[str, KEntityValue]


# exact declared profiles prevent opaque or foreign records from supplying move semantics
def ReadMoveRecords(Model: DocumentModel) -> dict[int, MoveRecord]:
    Segments = tuple(
        Value for Value in Model.Segments if Value.Metadata.Header.SegmentId == 0
    )
    if len(Segments) != 1:
        raise ValueError("Fusion Move has no unique design segment")
    Segment = Segments[0]
    Declared = {Entry.ClassGuid.upper(): Entry for Entry in Segment.Metadata.Classes}
    Catalog = {Value.ClassGuid.upper(): Value for Value in Segment.Profile.Classes}
    Result: dict[int, MoveRecord] = {}
    for Record in Segment.Records:
        if not Record.IsPrimary or not Record.Groups:
            continue
        Identity = Record.Groups[0].ClassGuid.upper()
        KindValue = KMoveClasses.get(Identity)
        if KindValue is None:
            continue
        Groups = tuple(
            Group
            for Piece in Segment.Records
            if Piece.ObjectId == Record.ObjectId
            for Group in Piece.Groups
        )
        Entry = Declared[Identity]
        Matches = tuple(
            Value
            for Value in (Catalog[Identity],)
            if Value.SchemaVersion == Entry.SchemaVersion
            and Value.BaseGuid.upper() == Entry.BaseGuid.upper()
        )
        if (
            len(Matches) != 1
            or Entry.SchemaVersion != KindValue[2]
            or Matches[0].IsOpaque
            or Entry.ClassSpace != KindValue[1]
            or any(Group.Opaque is not None for Group in Groups)
        ):
            raise ValueError("Fusion Move record has an unqualified native profile")
        Result[Record.ObjectId] = MoveRecord(
            Record.ObjectId,
            KindValue[0],
            {
                Field.FieldName: Field.Value
                for Group in Groups
                for Field in Group.Fields
            },
        )
    return Result


# move links must identify local typed operands rather than occurrences or cross asset substitutes
def ResolveField(
    Records: Mapping[int, MoveRecord],
    Record: MoveRecord,
    FieldName: str,
    ClassName: str,
) -> MoveRecord:
    Value = Record.Fields.get(FieldName)
    if not isinstance(Value, LocalRef):
        raise ValueError("Fusion Move field is not a local entity reference")
    Target = Records.get(Value.ObjectId)
    if Target is None or Target.ClassName != ClassName:
        raise ValueError("Fusion Move field has a missing or incompatible target")
    return Target


# counted move operands must exhaust their explicitly typed reference sequence
def LinkedNodes(
    Records: Mapping[int, MoveRecord], Record: MoveRecord, FieldName: str
) -> tuple[MoveRecord, ...]:
    Value = Record.Fields.get(FieldName)
    if not isinstance(Value, ValueSeries) or any(
        not isinstance(Entry, LocalRef) for Entry in Value.Items
    ):
        raise ValueError("Fusion Move selection is not a local reference sequence")
    Identities = tuple(
        Entry.ObjectId for Entry in Value.Items if isinstance(Entry, LocalRef)
    )
    if any(Identity not in Records for Identity in Identities) or len(
        set(Identities)
    ) != len(Identities):
        raise ValueError("Fusion Move selection is missing or repeated")
    return tuple(Records[Identity] for Identity in Identities)


# unsupported saved control states remain explicit instead of being normalized to a translation
def RequireFields(Record: MoveRecord, Expected: dict[str, KEntityValue]) -> None:
    for FieldName, Value in Expected.items():
        if FieldName not in Record.Fields or Record.Fields[FieldName] != Value:
            raise ValueError(f"Unsupported Fusion Move {Record.ClassName}.{FieldName}")


# the descriptor scope must retain its complete typed value object before comparison with the current asset
def ObjectFields(Value: KEntityValue) -> dict[str, KEntityValue]:
    if isinstance(Value, OptionalValue):
        Value = Value.Value
    if not isinstance(Value, ValueObject) or any(
        Group.Opaque is not None for Group in Value.Groups
    ):
        raise ValueError("Fusion Move scope has no complete typed value")
    return {
        Field.FieldName: Field.Value for Group in Value.Groups for Field in Group.Fields
    }
