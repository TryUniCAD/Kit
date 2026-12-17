from collections import Counter
from collections.abc import Sequence
from struct import unpack_from as UnpackFrom

from convert.adapters.solidworks.Container.Archive import ArchiveError
from convert.adapters.solidworks.Container.ArchiveCursor import ArchiveCursor
from convert.adapters.solidworks.Core.NativeMarker import NativeMarker
from convert.adapters.solidworks.Sketch.Cursor import SketchArchive
from convert.adapters.solidworks.Sketch.Members import ReadPointMut


# the marker starts ten bytes into a member and the next member owns its own identity
def InlinePoint(Data: bytes, Item: NativeMarker) -> bool:
    if (
        Item.coordinates_metres is None
        or Item.endpoint_indices is not None
        or Item.object_index is None
        or Item.object_index <= 0
        or Item.data[64:66] != b"\x1e\x00"
        or Item.data[21:23] != bytes(2)
        or Item.data[35:37] != bytes(2)
        or Item.data[86:90] != bytes(4)
    ):
        return False
    Cursor = SketchArchive(ArchiveCursor(Data, Item.offset - 10, 1, {}, {}))
    try:
        Identity, Tally, Coordinates = ReadPointMut(Cursor)
    except ArchiveError:
        return False
    return (
        Cursor.Offset == Item.offset + 132
        and not Cursor.PointReferences
        and Identity == Item.object_index
        and Tally == Item.native_kind
        and Tally >= 0
        and Coordinates == Item.coordinates_metres
    )


# a counted sketch array distinguishes standalone planar points from circular curve handles
def CountedPoints(
    Data: bytes, Markers: Sequence[NativeMarker], Start: int
) -> dict[int, int]:
    if not Markers or Markers[0].offset < Start + 14:
        return {}
    Count = int(UnpackFrom("<i", Data, Markers[0].offset - 14)[0])
    if not 0 < Count < len(Markers):
        return {}
    Last = Markers[Count - 1]
    if Last.length < 146:
        return {}
    Lines = int(UnpackFrom("<i", Data, Markers[Count].offset - 14)[0])
    if not 0 <= Lines <= len(Markers) - Count:
        return {}
    Points = Markers[:Count]
    Multiplicity = Counter(Item.object_index for Item in Points)
    Result: dict[int, int] = {}
    for Index, Item in enumerate(Points):
        if Multiplicity[Item.object_index] != 1:
            continue
        if Index + 1 == Count:
            if Item.length != 146 and not (
                Item.length == 158 and Last.data[132:144] == bytes(12)
            ):
                continue
        elif Item.length != 142:
            continue
        if InlinePoint(Data, Item):
            Result[Item.offset] = Index
    return Result
