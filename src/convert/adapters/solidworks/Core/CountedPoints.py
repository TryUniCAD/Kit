from collections import Counter
from collections.abc import Sequence
from math import isfinite as Finite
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


# the external wrapper has variable length but the planar point member ends at the next table boundary
def ProxyPoints(
    Data: bytes, Markers: Sequence[NativeMarker], Start: int
) -> dict[int, tuple[float, float]]:
    if not Markers or Markers[0].offset < Start + 14:
        return {}
    Count = UnpackFrom("<i", Data, Markers[0].offset - 14)[0]
    if not 0 < Count < len(Markers):
        return {}
    Lines = UnpackFrom("<i", Data, Markers[Count].offset - 14)[0]
    if not 0 <= Lines <= len(Markers) - Count:
        return {}
    Members = Markers[:Count]
    Multiplicity = Counter(Item.object_index for Item in Members)
    Result: dict[int, tuple[float, float]] = {}
    for Slot, Item in enumerate(Members):
        Raw = Item.data
        if (
            len(Raw) < 212
            or Raw[:17] != bytes.fromhex("ffff1f0003ffffffffffffffff000080bf")
            or Raw[21:23] != bytes(2)
            or Raw[27:35] != bytes.fromhex("01000000000080bf")
            or Item.semantic != "reference"
            or Item.profile_role != 1
            or Item.coordinates_mm is not None
            or Item.object_index is None
            or Multiplicity[Item.object_index] != 1
            or Data[Item.offset - 10 : Item.offset - 4] != bytes.fromhex("010000000000")
            or not 0x8000 < UnpackFrom("<H", Raw, 35)[0] < 0xFFFF
        ):
            continue
        Tail = 109 if Slot + 1 == Count else 105
        Body = len(Raw) - Tail
        Label = Raw.find(bytes.fromhex("fffeff"), 37, Body)
        if Label < 0 or Label + 4 + 2 * Raw[Label + 3] != Body:
            continue
        try:
            Text = Raw[Label + 4 : Body].decode("utf-16le")
        except UnicodeError:
            continue
        if Text and (
            not Text.isprintable() or Text.count("@") != 1 or not all(Text.split("@"))
        ):
            continue
        if Raw[Body : Body + 29] != bytes.fromhex(
            "0400000000000000000000000000000000f03f00000000000000001e00"
        ) or Raw[Body + 45 : Body + 95] != bytes.fromhex(
            "06000000000000000000feffffff"
        ) + bytes(
            36
        ):
            continue
        X, Y = UnpackFrom("<dd", Raw, Body + 29)
        if Finite(X * 1000) and Finite(Y * 1000):
            Result[Item.offset] = (X, Y)
    return Result
