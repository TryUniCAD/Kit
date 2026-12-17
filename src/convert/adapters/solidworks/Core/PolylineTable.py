from collections.abc import Sequence
from struct import unpack_from as UnpackFrom

from convert.adapters.solidworks.Container.Archive import (
    ArchiveError,
    KClassRefKind,
    KDefinitionKind,
    ReadTag,
)
from convert.adapters.solidworks.Container.ArchiveCursor import ArchiveCursor
from convert.adapters.solidworks.Core.NativeMarker import NativeMarker
from convert.adapters.solidworks.Sketch.Cursor import SketchArchive
from convert.adapters.solidworks.Sketch.Members import ReadLineItem, ReadPointMut


# two independent local line references must address the incident edges in either order
def IncidentLines(
    StreamData: bytes, Point: NativeMarker, Slots: set[int], LastItem: bool
) -> int | None:
    if (
        Point.length not in (162 + 4 * LastItem, 178 + 4 * LastItem)
        or Point.data[64:66] != b"\x1e\x00"
        or Point.data[35:37] != bytes(2)
    ):
        return None
    if (
        Point.native_kind < 0
        or Point.profile_role != 1
        or Point.data[21:23] != bytes(2)
    ):
        return None
    First = ReadTag(StreamData, Point.offset + 86)
    Second = ReadTag(StreamData, Point.offset + 86 + First.size + 10)
    if Second.kind != KClassRefKind or Second.size != 2 or Second.index == 0:
        return None
    if First.kind == KDefinitionKind and First.class_name == "sgLineHandle":
        Parent = ArchiveCursor(StreamData, Point.offset - 10, Second.index, {}, {})
    elif (
        First.kind == KClassRefKind and First.index == Second.index and First.size == 2
    ):
        Parent = ArchiveCursor(
            StreamData,
            Point.offset - 10,
            Second.index + 1,
            {Second.index: "sgLineHandle"},
            {},
        )
    else:
        return None
    Cursor = SketchArchive(Parent)
    Identity, Tally, Position = ReadPointMut(Cursor)
    if (
        Cursor.Offset != Point.offset + Point.length - 10 - 4 * LastItem
        or Identity != Point.object_index
        or Identity <= 0
        or Tally != Point.native_kind
        or Position != Point.coordinates_metres
        or len(Cursor.Handles) != 2
        or set(Cursor.Handles.values()) != {(SlotIndex, -1, 0) for SlotIndex in Slots}
    ):
        return None
    return Second.index


# candidate cycles can include arcs whose endpoint fields also resemble straight segments
def IsPolyline(
    StreamData: bytes,
    Markers: Sequence[NativeMarker],
    Start: int,
    Offsets: tuple[int, ...],
) -> bool:
    if (
        not Markers
        or Markers[0].offset < Start + 14
        or len(Offsets) != 12
        or len(set(Offsets)) != 12
    ):
        return False
    Count = UnpackFrom("<i", StreamData, Markers[0].offset - 14)[0]
    if not 0 < Count < len(Markers) or Markers[Count - 1].length < 146:
        return False
    TableSize = UnpackFrom("<i", StreamData, Markers[Count].offset - 14)[0]
    if not 6 <= TableSize <= len(Markers) - Count:
        return False
    Index = {
        EntryValue.offset: SlotIndex for SlotIndex, EntryValue in enumerate(Markers)
    }
    Lines = [Index[Offset] - Count for Offset in Offsets[:6]]
    Points = [Index[Offset] for Offset in Offsets[6:]]
    if any(not 0 <= SlotIndex < TableSize for SlotIndex in Lines) or any(
        SlotIndex >= Count for SlotIndex in Points
    ):
        return False
    if (
        len({Markers[SlotIndex].object_index for SlotIndex in Points}) != 6
        or len({Markers[Count + SlotIndex].object_index for SlotIndex in Lines}) != 6
    ):
        return False
    return HasLineCycle(StreamData, Markers, Count, Lines, Points)


# incident handles must close the same ordered loop as the six endpoint pairs
def HasLineCycle(
    StreamData: bytes,
    Markers: Sequence[NativeMarker],
    Count: int,
    Lines: list[int],
    Points: list[int],
) -> bool:
    Classes: set[int] = set()
    try:
        for Position, SlotIndex in enumerate(Lines):
            LineItem = Markers[Count + SlotIndex]
            if (
                LineItem.length < 92
                or LineItem.construction
                or LineItem.data[35:37] != bytes(2)
            ):
                return False
            Cursor = SketchArchive(
                ArchiveCursor(StreamData, LineItem.offset - 10, 1, {}, {})
            )
            _, Identity, Flags, First, Second = ReadLineItem(Cursor, Count)
            Point = Markers[Points[Position]]
            if (
                Cursor.Offset != LineItem.offset + 82
                or Identity <= 0
                or Identity != LineItem.object_index
                or Flags not in (4, 68, 132)
                or (First, Second) != LineItem.endpoint_indices
                or {First, Second} != {Points[Position], Points[(Position + 1) % 6]}
            ):
                return False
            Handle = IncidentLines(
                StreamData,
                Point,
                {Lines[Position - 1], SlotIndex},
                Points[Position] == Count - 1,
            )
            if Handle is None:
                return False
            Classes.add(Handle)
    except ArchiveError:
        return False
    return len(Classes) == 1
