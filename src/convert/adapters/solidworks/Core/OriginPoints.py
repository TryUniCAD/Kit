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
def IsOriginMember(
    EntryValue: NativeMarker, Anchor: bytes, Owner: int, Handle: int
) -> bool:
    StreamData = EntryValue.data
    if (
        len(StreamData) < 317
        or EntryValue.locus != "04000200"
        or EntryValue.profile_role != 1
        or EntryValue.object_index is None
        or not 0 < EntryValue.object_index < 0x80000000
        or EntryValue.endpoint_indices is not None
        or EntryValue.coordinates_mm is not None
        or EntryValue.native_kind < 1
        or StreamData[21:23] != bytes(2)
    ):
        return False
    try:
        ClassTags = tuple(
            ReadTag(StreamData, PositionValue)
            for PositionValue in (35, 37, 39, 41, 130)
        )
        if any(
            ClassTag.kind != KClassRefKind or ClassTag.size != 2 or ClassTag.index == 0
            for ClassTag in ClassTags
        ):
            return False
        if (
            ClassTags[1].index != ClassTags[0].index + 2
            or ClassTags[2].index != ClassTags[0].index + 4
            or len({ClassTag.index for ClassTag in ClassTags}) != 5
            or ClassTags[4].token != Handle
        ):
            return False
        if (
            StreamData[41:58] != Anchor[:17]
            or StreamData[62:154] != Anchor[21:113]
            or StreamData[158:212] != Anchor[117:171]
        ):
            return False
        if (
            StreamData[43:46] != b"\x02\x00\x00"
            or UnpackFrom("<I", StreamData, 122)[0] != Owner
            or StreamData[132:142] != KOriginHandle[-10:]
            or StreamData[202:212] != bytes(10)
        ):
            return False
        Cursor = FieldCursor(StreamData, 212)
        Label = Cursor.ReadText()
        if not Label or Cursor.Offset != len(StreamData) - 105:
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
            and Cursor.Offset == len(StreamData) - 10
        )
    except ArchiveError:
        return False


# dimensions and the earlier proxy declaration must agree on a single counted local point
def OriginPoints(
    StreamData: bytes,
    Markers: Sequence[NativeMarker],
    Start: int,
    Dimensions: Sequence[NativeDimension],
    Origins: tuple[tuple[int, int | None, int | None], ...],
    Proxies: dict[int, tuple[float, float]],
) -> dict[int, int]:
    if not any(Dimension.AxisClass is not None for Dimension in Dimensions):
        return {}
    if len(Origins) != 1 or not Markers or Markers[0].offset < Start + 14:
        return {}
    Owner, Begin, EndIndex = Origins[0]
    if (
        Begin is None
        or EndIndex is None
        or not 0 <= Begin < EndIndex <= Start
        or StreamData.count(KOriginHandle, Begin, EndIndex) != 1
    ):
        return {}
    Count = UnpackFrom("<i", StreamData, Markers[0].offset - 14)[0]
    if not 0 < Count < len(Markers) or Markers[Count - 1].length < 146:
        return {}
    Lines = UnpackFrom("<i", StreamData, Markers[Count].offset - 14)[0]
    if not 0 <= Lines <= len(Markers) - Count:
        return {}
    Index = StreamData.find(KWrapper, EndIndex, Start)
    if (
        Index < 0
        or Index + len(KWrapper) + 171 > Start
        or StreamData.count(KWrapper, EndIndex, Start) != 1
    ):
        return {}
    Anchor = StreamData[Index + len(KWrapper) : Index + len(KWrapper) + 171]
    return MatchOriginsMut(
        StreamData, Markers, Dimensions, Count, Anchor, Owner, Proxies
    )


# two dimension operands can prove only a single local origin identity
def MatchOriginsMut(
    StreamData: bytes,
    Markers: Sequence[NativeMarker],
    Dimensions: Sequence[NativeDimension],
    Count: int,
    Anchor: bytes,
    Owner: int,
    Proxies: dict[int, tuple[float, float]],
) -> dict[int, int]:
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
        for Operand in Dimension.operands:
            EntryValue = Markers[Operand.entity_index]
            if (
                Operand.entity_index + 1 >= Count
                or sum(
                    Member.object_index == EntryValue.object_index
                    for Member in Markers[:Count]
                )
                != 1
            ):
                continue
            if (
                EntryValue.data[62:122] == Anchor[21:81]
                and EntryValue.data[142:154] == Anchor[101:113]
                and EntryValue.data[158:212] == Anchor[117:171]
            ):
                _ = Proxies.pop(EntryValue.offset, None)
            if StreamData[
                EntryValue.offset - 10 : EntryValue.offset - 4
            ] == b"\x01" + bytes(5) and IsOriginMember(
                EntryValue, Anchor, Owner, Operand.kind_code
            ):
                Result[EntryValue.offset] = Owner
    return Result if len(Result) == 1 else {}
