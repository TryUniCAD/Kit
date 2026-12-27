from collections import Counter
from collections.abc import Sequence
from math import isfinite as Finite
from struct import unpack_from as UnpackFrom

from convert.adapters.solidworks.Container.Format import KSerializedStringMarker
from convert.adapters.solidworks.Container.Archive import ArchiveError
from convert.adapters.solidworks.Container.ArchiveCursor import ArchiveCursor
from convert.adapters.solidworks.Core.NativeMarker import NativeMarker
from convert.adapters.solidworks.Sketch.Cursor import SketchArchive
from convert.adapters.solidworks.Sketch.Members import ReadPointMut


# the marker starts ten bytes into a member and the next member owns its own identity
def IsInlinePoint(StreamData: bytes, EntryValue: NativeMarker) -> bool:
    if (
        EntryValue.coordinates_metres is None
        or EntryValue.endpoint_indices is not None
        or EntryValue.object_index is None
        or EntryValue.object_index <= 0
        or EntryValue.data[64:66] != b"\x1e\x00"
        or EntryValue.data[21:23] != bytes(2)
        or EntryValue.data[35:37] != bytes(2)
        or EntryValue.data[86:90] != bytes(4)
    ):
        return False
    Cursor = SketchArchive(ArchiveCursor(StreamData, EntryValue.offset - 10, 1, {}, {}))
    try:
        Identity, Tally, Coordinates = ReadPointMut(Cursor)
    except ArchiveError:
        return False
    return (
        Cursor.Offset == EntryValue.offset + 132
        and not Cursor.PointReferences
        and Identity == EntryValue.object_index
        and Tally == EntryValue.native_kind
        and Tally >= 0
        and Coordinates == EntryValue.coordinates_metres
    )


# a counted sketch array distinguishes standalone planar points from circular curve handles
def CountedPoints(
    StreamData: bytes, Markers: Sequence[NativeMarker], Start: int
) -> dict[int, int]:
    if not Markers or Markers[0].offset < Start + 14:
        return {}
    Count = int(UnpackFrom("<i", StreamData, Markers[0].offset - 14)[0])
    if not 0 < Count < len(Markers):
        return {}
    LastItem = Markers[Count - 1]
    if LastItem.length < 146:
        return {}
    Lines = int(UnpackFrom("<i", StreamData, Markers[Count].offset - 14)[0])
    if not 0 <= Lines <= len(Markers) - Count:
        return {}
    Points = Markers[:Count]
    Multiplicity = Counter(EntryValue.object_index for EntryValue in Points)
    Result: dict[int, int] = {}
    for Index, EntryValue in enumerate(Points):
        if Multiplicity[EntryValue.object_index] != 1:
            continue
        if Index + 1 == Count:
            if EntryValue.length != 146 and not (
                EntryValue.length == 158 and LastItem.data[132:144] == bytes(12)
            ):
                continue
        elif EntryValue.length != 142:
            continue
        if IsInlinePoint(StreamData, EntryValue):
            Result[EntryValue.offset] = Index
    return Result


# the external wrapper has variable length but the planar point member ends at the next table boundary
def ProxyPoints(
    StreamData: bytes, Markers: Sequence[NativeMarker], Start: int
) -> dict[int, tuple[float, float]]:
    if not Markers or Markers[0].offset < Start + 14:
        return {}
    Count = UnpackFrom("<i", StreamData, Markers[0].offset - 14)[0]
    if not 0 < Count < len(Markers):
        return {}
    Lines = UnpackFrom("<i", StreamData, Markers[Count].offset - 14)[0]
    if not 0 <= Lines <= len(Markers) - Count:
        return {}
    Members = Markers[:Count]
    Multiplicity = Counter(EntryValue.object_index for EntryValue in Members)
    Result: dict[int, tuple[float, float]] = {}
    for SlotIndex, EntryValue in enumerate(Members):
        RawData = EntryValue.data
        if (
            len(RawData) < 212
            or RawData[:17] != bytes.fromhex("ffff1f0003ffffffffffffffff000080bf")
            or RawData[21:23] != bytes(2)
            or RawData[27:35] != bytes.fromhex("01000000000080bf")
            or EntryValue.semantic != "reference"
            or EntryValue.profile_role != 1
            or EntryValue.coordinates_mm is not None
            or EntryValue.object_index is None
            or Multiplicity[EntryValue.object_index] != 1
            or StreamData[EntryValue.offset - 10 : EntryValue.offset - 4]
            != bytes.fromhex("010000000000")
            or not 0x8000 < UnpackFrom("<H", RawData, 35)[0] < 0xFFFF
        ):
            continue
        TailSize = 109 if SlotIndex + 1 == Count else 105
        BodyStart = len(RawData) - TailSize
        if not HasProxyLabel(StreamData, EntryValue, BodyStart):
            continue
        if RawData[BodyStart : BodyStart + 29] != bytes.fromhex(
            "0400000000000000000000000000000000f03f00000000000000001e00"
        ) or RawData[BodyStart + 45 : BodyStart + 95] != bytes.fromhex(
            "06000000000000000000feffffff"
        ) + bytes(
            36
        ):
            continue
        PointX, PointY = UnpackFrom("<dd", RawData, BodyStart + 29)
        if Finite(PointX * 1000) and Finite(PointY * 1000):
            Result[EntryValue.offset] = (PointX, PointY)
    return Result


# variable length proxy labels must terminate at the measured planar member boundary
def HasProxyLabel(StreamData: bytes, EntryValue: NativeMarker, BodyStart: int) -> bool:
    RawData = EntryValue.data
    Label = RawData.find(KSerializedStringMarker, 37, BodyStart)
    if Label < 0 or Label + 4 + 2 * RawData[Label + 3] != BodyStart:
        return False
    try:
        LabelText = RawData[Label + 4 : BodyStart].decode("utf-16le")
    except UnicodeError:
        return False
    if LabelText in ("Vertex", "V\u00e9rtice"):
        return HasVertexFrame(StreamData, EntryValue, Label)
    if LabelText and (
        not LabelText.isprintable()
        or LabelText.count("@") != 1
        or not all(LabelText.split("@"))
    ):
        return False
    return True


# the external vertex member can introduce its component class or reuse an earlier tag
def HasVertexFrame(StreamData: bytes, EntryValue: NativeMarker, Label: int) -> bool:
    RawData = EntryValue.data
    Declaration = bytes.fromhex("ffff01000e00") + b"moCompVertex_c"
    if (
        Label < 64
        or StreamData.count(Declaration, 0, EntryValue.offset + 59) != 1
        or RawData[17:21] != bytes.fromhex("01000000")
        or RawData[23:27] != bytes.fromhex("04000200")
        or RawData[Label - 10 : Label] != bytes(10)
    ):
        return False
    Wrapper, Reference, Component = UnpackFrom("<3H", RawData, 35)
    if Reference != Wrapper + 2 or Reference >= 0xFFFF:
        return False
    if Component == 0xFFFF:
        if RawData[39:59] != Declaration:
            return False
        Index = 59
    elif (
        0x8000 < Component < 0xFFFF
        and Component not in (Wrapper, Reference)
        and StreamData.find(Declaration, 0, EntryValue.offset) >= 0
    ):
        Index = 41
    else:
        return False
    Handle = UnpackFrom("<H", RawData, Index)[0]
    return (
        0x8000 < Handle < 0xFFFF
        and Handle not in (Wrapper, Reference, Component)
        and RawData[Index + 2 : Index + 5] == bytes.fromhex("020000")
    )


# spatial points must consume a complete member inside a counted point table
def SpatialPoints(
    StreamData: bytes, Markers: Sequence[NativeMarker], Start: int
) -> dict[int, tuple[int, tuple[float, ...]]]:
    if not Markers or Markers[0].offset < Start + 14:
        return {}
    Count = int(UnpackFrom("<i", StreamData, Markers[0].offset - 14)[0])
    if not 0 < Count < len(Markers):
        return {}
    Lines = int(UnpackFrom("<i", StreamData, Markers[Count].offset - 14)[0])
    if not 0 <= Lines <= len(Markers) - Count:
        return {}
    Points = Markers[:Count]
    Multiplicity = Counter(Point.object_index for Point in Points)
    Result: dict[int, tuple[int, tuple[float, ...]]] = {}
    for SlotIndex, Point in enumerate(Points):
        if (
            Point.length != 166
            or Point.object_index is None
            or Point.object_index <= 0
            or Multiplicity[Point.object_index] != 1
            or Point.data[21:23] != bytes(2)
            or Point.data[35:37] != bytes(2)
            or Point.data[64:66] != b"\x0e\x00"
        ):
            continue
        Cursor = SketchArchive(ArchiveCursor(StreamData, Point.offset - 10, 1, {}, {}))
        try:
            Identity, Tally, Coordinates = ReadPointMut(Cursor, Dimension=3)
        except ArchiveError:
            continue
        if (
            Cursor.Offset == Point.offset + 156
            and not Cursor.PointReferences
            and Identity == Point.object_index
            and Tally == Point.native_kind
            and Tally >= 0
        ):
            Result[Point.offset] = (SlotIndex, Coordinates)
    return Result
