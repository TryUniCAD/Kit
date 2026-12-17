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
    Data: bytes, Point: NativeMarker, Slots: set[int], Last: bool
) -> int | None:
    if (
        Point.length not in (162 + 4 * Last, 178 + 4 * Last)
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
    First = ReadTag(Data, Point.offset + 86)
    Second = ReadTag(Data, Point.offset + 86 + First.size + 10)
    if Second.kind != KClassRefKind or Second.size != 2 or Second.index == 0:
        return None
    if First.kind == KDefinitionKind and First.class_name == "sgLineHandle":
        Parent = ArchiveCursor(Data, Point.offset - 10, Second.index, {}, {})
    elif (
        First.kind == KClassRefKind and First.index == Second.index and First.size == 2
    ):
        Parent = ArchiveCursor(
            Data,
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
        Cursor.Offset != Point.offset + Point.length - 10 - 4 * Last
        or Identity != Point.object_index
        or Identity <= 0
        or Tally != Point.native_kind
        or Position != Point.coordinates_metres
        or len(Cursor.Handles) != 2
        or set(Cursor.Handles.values()) != {(Slot, -1, 0) for Slot in Slots}
    ):
        return None
    return Second.index


# candidate cycles can include arcs whose endpoint fields also resemble straight segments
def PolylineTable(
    Data: bytes, Markers: Sequence[NativeMarker], Start: int, Offsets: tuple[int, ...]
) -> bool:
    if (
        not Markers
        or Markers[0].offset < Start + 14
        or len(Offsets) != 12
        or len(set(Offsets)) != 12
    ):
        return False
    Count = UnpackFrom("<i", Data, Markers[0].offset - 14)[0]
    if not 0 < Count < len(Markers) or Markers[Count - 1].length < 146:
        return False
    Size = UnpackFrom("<i", Data, Markers[Count].offset - 14)[0]
    if not 6 <= Size <= len(Markers) - Count:
        return False
    Index = {Item.offset: Slot for Slot, Item in enumerate(Markers)}
    Lines = [Index[Offset] - Count for Offset in Offsets[:6]]
    Points = [Index[Offset] for Offset in Offsets[6:]]
    if any(not 0 <= Slot < Size for Slot in Lines) or any(
        Slot >= Count for Slot in Points
    ):
        return False
    if (
        len({Markers[Slot].object_index for Slot in Points}) != 6
        or len({Markers[Count + Slot].object_index for Slot in Lines}) != 6
    ):
        return False
    Classes: set[int] = set()
    try:
        for Position, Slot in enumerate(Lines):
            Line = Markers[Count + Slot]
            if Line.length < 92 or Line.construction or Line.data[35:37] != bytes(2):
                return False
            Cursor = SketchArchive(ArchiveCursor(Data, Line.offset - 10, 1, {}, {}))
            _, Identity, Flags, First, Second = ReadLineItem(Cursor, Count)
            Point = Markers[Points[Position]]
            if (
                Cursor.Offset != Line.offset + 82
                or Identity <= 0
                or Identity != Line.object_index
                or Flags not in (4, 68, 132)
                or (First, Second) != Line.endpoint_indices
                or {First, Second} != {Points[Position], Points[(Position + 1) % 6]}
            ):
                return False
            Handle = IncidentLines(
                Data, Point, {Lines[Position - 1], Slot}, Points[Position] == Count - 1
            )
            if Handle is None:
                return False
            Classes.add(Handle)
    except ArchiveError:
        return False
    return len(Classes) == 1
