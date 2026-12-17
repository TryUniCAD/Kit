from collections.abc import Sequence
from struct import unpack_from as UnpackFrom

from convert.adapters.solidworks.Container.Archive import (
    ArchiveError,
    KClassRefKind,
    ReadTag,
)
from convert.adapters.solidworks.Container.ArchiveCursor import FieldCursor
from convert.adapters.solidworks.Core.NativeDimension import NativeDimension
from convert.adapters.solidworks.Core.NativeMarker import NativeMarker

# the three nested definitions allocate distinct classes and their first instances in sequence
KWrapper = (
    b"\xff\xff\x01\x00\x0a\x00sgExtEnt_c"
    b"\xff\xff\x01\x00\x10\x00moSketchExtRef_w"
    b"\xff\xff\x01\x00\x17\x00moCompSketchEntHandle_c"
)


# the origin definition establishes the local point handle shape before any wrapper reuses it
KOriginHandle = (
    b"\xff\xff\x01\x00\x0d\x00sgPointHandle" + bytes(2) + b"\xff" * 4 + bytes(4)
)


# the resolved component ends before the feature id and has no configuration generation word
def OriginMember(Item: NativeMarker, Anchor: bytes, Owner: int, Handle: int) -> bool:
    Data = Item.data
    if (
        len(Data) < 317
        or Item.locus != "04000200"
        or Item.profile_role != 1
        or Item.object_index is None
        or not 0 < Item.object_index < 0x80000000
        or Item.endpoint_indices is not None
        or Item.coordinates_mm is not None
        or Item.native_kind < 1
        or Data[21:23] != bytes(2)
    ):
        return False
    try:
        Tags = tuple(ReadTag(Data, Pos) for Pos in (35, 37, 39, 41, 130))
        if any(
            Tag.kind != KClassRefKind or Tag.size != 2 or Tag.index == 0 for Tag in Tags
        ):
            return False
        if (
            Tags[1].index != Tags[0].index + 2
            or Tags[2].index != Tags[0].index + 4
            or len({Tag.index for Tag in Tags}) != 5
            or Tags[4].token != Handle
        ):
            return False
        if (
            Data[41:58] != Anchor[:17]
            or Data[62:154] != Anchor[21:113]
            or Data[158:212] != Anchor[117:171]
        ):
            return False
        if (
            Data[43:46] != b"\x02\x00\x00"
            or UnpackFrom("<I", Data, 122)[0] != Owner
            or Data[132:142] != KOriginHandle[-10:]
            or Data[202:212] != bytes(10)
        ):
            return False
        Cursor = FieldCursor(Data, 212)
        Label = Cursor.ReadText()
        if not Label or Cursor.Offset != len(Data) - 105:
            return False
        if (
            Cursor.ReadInts("<2HiHB") != (4, 0, 0, 0, 0)
            or Cursor.ReadPoint(1) != (1.0,)
            or Cursor.ReadInts("<2IH") != (0, 0, 30)
        ):
            return False
        if Cursor.ReadPoint(2) != (0.0, 0.0) or Cursor.ReadInts("<5Hi") != (
            6,
            0,
            0,
            0,
            0,
            -2,
        ):
            return False
        return (
            Cursor.ReadPoint(4) == (0.0,) * 4
            and Cursor.ReadInts("<2H") == (0, 0)
            and Cursor.Offset == len(Data) - 10
        )
    except ArchiveError:
        return False


# dimensions and the earlier proxy declaration must agree on a single counted local point
def OriginPoints(
    Data: bytes,
    Markers: Sequence[NativeMarker],
    Start: int,
    Dimensions: Sequence[NativeDimension],
    Origins: tuple[tuple[int, int | None, int | None], ...],
) -> dict[int, int]:
    if not any(Dimension.AxisClass is not None for Dimension in Dimensions):
        return {}
    if len(Origins) != 1 or not Markers or Markers[0].offset < Start + 14:
        return {}
    Owner, Begin, End = Origins[0]
    if (
        Begin is None
        or End is None
        or not 0 <= Begin < End <= Start
        or Data.count(KOriginHandle, Begin, End) != 1
    ):
        return {}
    Count = UnpackFrom("<i", Data, Markers[0].offset - 14)[0]
    if not 0 < Count < len(Markers) or Markers[Count - 1].length < 146:
        return {}
    Lines = UnpackFrom("<i", Data, Markers[Count].offset - 14)[0]
    if not 0 <= Lines <= len(Markers) - Count:
        return {}
    Index = Data.find(KWrapper, End, Start)
    if (
        Index < 0
        or Index + len(KWrapper) + 171 > Start
        or Data.count(KWrapper, End, Start) != 1
    ):
        return {}
    Anchor = Data[Index + len(KWrapper) : Index + len(KWrapper) + 171]
    Result: dict[int, int] = {}
    for Dimension in Dimensions:
        if Dimension.AxisClass is None or len(Dimension.operands) != 2:
            continue
        First, Second = Dimension.operands
        if (
            First.kind_code != Second.kind_code
            or First.entity_index == Second.entity_index
            or max(First.entity_index, Second.entity_index) >= Count
        ):
            continue
        for Op in Dimension.operands:
            Item = Markers[Op.entity_index]
            if (
                Op.entity_index + 1 >= Count
                or sum(M.object_index == Item.object_index for M in Markers[:Count])
                != 1
            ):
                continue
            if Data[Item.offset - 10 : Item.offset - 4] == b"\x01" + bytes(
                5
            ) and OriginMember(Item, Anchor, Owner, Op.kind_code):
                Result[Item.offset] = Owner
    return Result if len(Result) == 1 else {}
