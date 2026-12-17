from collections.abc import Sequence
from struct import unpack_from as UnpackFrom

from convert.adapters.solidworks.Container.Archive import ArchiveError
from convert.adapters.solidworks.Container.ArchiveCursor import ArchiveCursor
from convert.adapters.solidworks.Core.NativeMarker import NativeMarker
from convert.adapters.solidworks.Sketch.Cursor import SketchArchive
from convert.adapters.solidworks.Sketch.Members import ReadMember, ReadPointSlot


# the marker starts after the inline member mode and two local identifiers
def ConstructionMember(
    Data: bytes, Item: NativeMarker, Points: Sequence[NativeMarker], Last: bool
) -> bool:
    if (
        Item.profile_role != 2
        or Item.locus != "04000200"
        or Item.endpoint_indices is None
        or Item.coordinates_mm is not None
        or Item.length < 82
        or (Last and (Item.length < 86 or Item.data[82:86] != bytes(4)))
        or (not Last and Item.length != 92)
        or Item.object_index is None
        or Item.object_index <= 0
    ):
        return False
    Cursor = SketchArchive(ArchiveCursor(Data, Item.offset - 10, 1, {}, {}))
    try:
        if Cursor.ReadInts("<H") != (2,):
            return False
        _, Identity, Flags, Secondary, Tally, External = ReadMember(Cursor)
        if (
            Identity != Item.object_index
            or Flags != 12
            or Secondary != 0
            or External != 0
            or Tally != Item.native_kind
            or Tally < 0
            or Cursor.Offset != Item.offset + 64
        ):
            return False
        A, B = ReadPointSlot(Cursor), ReadPointSlot(Cursor)
        if (
            (A, B) != Item.endpoint_indices
            or min(A, B) < 0
            or max(A, B) >= len(Points)
            or A == B
            or Cursor.ReadInts("<HH") != (0, 0)
            or Cursor.ReadPoint(1) != (-1.0,)
            or Cursor.ReadInts("<H") != (0,)
            or Cursor.Offset != Item.offset + 82
        ):
            return False
    except ArchiveError:
        return False
    for Point in (Points[A], Points[B]):
        if (
            Point.coordinates_mm is None
            or Point.locus not in {"04000200", "05000100"}
            or Point.length < 82
            or Point.endpoint_indices is not None
            or UnpackFrom("<H", Data, Point.offset - 10)[0] not in (0, 1)
            or Point.data[64:66] != b"\x1e\x00"
            or UnpackFrom("<dd", Point.data, 66) != Point.coordinates_metres
        ):
            return False
    return Points[A].coordinates_mm != Points[B].coordinates_mm


# only the declared line table can supply construction members and never the trailing constraints
def ConstructionLines(
    Data: bytes, Markers: Sequence[NativeMarker], Start: int
) -> set[int]:
    if not Markers or Markers[0].offset < Start + 14:
        return set()
    Count = int(UnpackFrom("<i", Data, Markers[0].offset - 14)[0])
    if not 2 <= Count < len(Markers):
        return set()
    Size = int(UnpackFrom("<i", Data, Markers[Count].offset - 14)[0])
    if Size < 1 or Count + Size > len(Markers):
        return set()
    Points = Markers[:Count]
    return {
        Item.offset
        for Index, Item in enumerate(Markers[Count : Count + Size])
        if ConstructionMember(Data, Item, Points, Index == Size - 1)
    }
