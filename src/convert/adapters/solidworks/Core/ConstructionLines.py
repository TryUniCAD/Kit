from collections.abc import Sequence
from struct import unpack_from as UnpackFrom

from convert.adapters.solidworks.Container.Archive import ArchiveError
from convert.adapters.solidworks.Container.ArchiveCursor import ArchiveCursor
from convert.adapters.solidworks.Core.NativeMarker import NativeMarker
from convert.adapters.solidworks.Sketch.Cursor import SketchArchive
from convert.adapters.solidworks.Sketch.Members import ReadMember, ReadPointSlot


# the marker starts after the inline member mode and two local identifiers
def IsGuideMember(
    StreamData: bytes,
    EntryValue: NativeMarker,
    Points: Sequence[NativeMarker],
    LastItem: bool,
) -> bool:
    if (
        EntryValue.profile_role != 2
        or EntryValue.locus != "04000200"
        or EntryValue.endpoint_indices is None
        or EntryValue.coordinates_mm is not None
        or EntryValue.length < 82
        or (LastItem and (EntryValue.length < 86 or EntryValue.data[82:86] != bytes(4)))
        or (not LastItem and EntryValue.length != 92)
        or EntryValue.object_index is None
        or EntryValue.object_index <= 0
    ):
        return False
    Cursor = SketchArchive(ArchiveCursor(StreamData, EntryValue.offset - 10, 1, {}, {}))
    try:
        if Cursor.ReadInts("<H") != (2,):
            return False
        _, Identity, Flags, Secondary, Tally, External = ReadMember(Cursor)
        if (
            Identity != EntryValue.object_index
            or Flags != 12
            or Secondary != 0
            or External != 0
            or Tally != EntryValue.native_kind
            or Tally < 0
            or Cursor.Offset != EntryValue.offset + 64
        ):
            return False
        FirstSlot, SecondSlot = ReadPointSlot(Cursor), ReadPointSlot(Cursor)
        if (
            (FirstSlot, SecondSlot) != EntryValue.endpoint_indices
            or min(FirstSlot, SecondSlot) < 0
            or max(FirstSlot, SecondSlot) >= len(Points)
            or FirstSlot == SecondSlot
            or Cursor.ReadInts("<HH") != (0, 0)
            or Cursor.ReadPoint(1) != (-1.0,)
            or Cursor.ReadInts("<H") != (0,)
            or Cursor.Offset != EntryValue.offset + 82
        ):
            return False
    except ArchiveError:
        return False
    for Point in (Points[FirstSlot], Points[SecondSlot]):
        if (
            Point.coordinates_mm is None
            or Point.locus not in {"04000200", "05000100"}
            or Point.length < 82
            or Point.endpoint_indices is not None
            or UnpackFrom("<H", StreamData, Point.offset - 10)[0] not in (0, 1)
            or Point.data[64:66] != b"\x1e\x00"
            or UnpackFrom("<dd", Point.data, 66) != Point.coordinates_metres
        ):
            return False
    return Points[FirstSlot].coordinates_mm != Points[SecondSlot].coordinates_mm


# only the declared line table can supply construction members and never the trailing constraints
def ReadGuideLines(
    StreamData: bytes, Markers: Sequence[NativeMarker], Start: int
) -> set[int]:
    if not Markers or Markers[0].offset < Start + 14:
        return set()
    Count = int(UnpackFrom("<i", StreamData, Markers[0].offset - 14)[0])
    if not 2 <= Count < len(Markers):
        return set()
    TableSize = int(UnpackFrom("<i", StreamData, Markers[Count].offset - 14)[0])
    if TableSize < 1 or Count + TableSize > len(Markers):
        return set()
    Points = Markers[:Count]
    return {
        EntryValue.offset
        for Index, EntryValue in enumerate(Markers[Count : Count + TableSize])
        if IsGuideMember(StreamData, EntryValue, Points, Index == TableSize - 1)
    }
