from collections.abc import Sequence
from math import isclose as IsClose
from struct import unpack_from as UnpackFrom

from convert.adapters.solidworks.Core.NativeMarker import NativeMarker

# the serialized edge label anchors a pair of point handles after a unit parameter interval
KEdgeLabel = b"\xff\xfe\xff\x04" + "Edge".encode("utf-16le")


# the archive declares a straight backup class before reusing its local class handles
KLineClass = b"\xff\xff\x01\x00\x14\x00moLineBackedUpData_c"

# nested point declarations allocate their class after the enclosing line object
KPointClass = b"\xff\xff\x01\x00\x15\x00moPointBackedUpData_c"


# serialized class numbers vary between files and must be corroborated in this stream
def LineLayout(Stream: bytes, End: int) -> bool:
    Owner = Stream.rfind(KLineClass, 0, End)
    if Owner < 0:
        return False
    After = Owner + len(KLineClass)
    if After == End:
        return True
    ClassIds: tuple[int, int] = UnpackFrom("<HH", Stream, End - 2)
    LineId, PointId = ClassIds
    if not 0x8000 <= LineId < 0xFFFF:
        return False
    if Stream.startswith(KPointClass, After):
        return PointId == LineId + 2
    return Stream[After : After + 2] == Stream[End : End + 2] and LineId != PointId


# a cached edge endpoint must agree with the addressed sketch point in the same planar frame
def MatchesPoint(Point: NativeMarker, Data: bytes, Offset: int) -> bool:
    Coordinates = Point.coordinates_metres
    if (
        Coordinates is None
        or Point.native_kind != 0
        or Point.profile_role != 1
        or Point.locus not in {"04000200", "05000100"}
        or Point.length not in (142, 146)
        or Point.endpoint_indices is not None
    ):
        return False
    X, Y, Z = UnpackFrom("<ddd", Data, Offset)
    return (
        Z == 0.0
        and IsClose(X, Coordinates[0], rel_tol=0.0, abs_tol=1e-13)
        and IsClose(Y, Coordinates[1], rel_tol=0.0, abs_tol=1e-13)
    )


# only a straight edge with two independent coordinate matches owns a projected line
def ProjectedEnds(
    Marker: NativeMarker, Points: Sequence[NativeMarker], Stream: bytes
) -> tuple[int, int] | None:
    Data = Marker.data
    Label = Data.find(KEdgeLabel)
    if (
        Marker.native_kind != 1
        or Marker.profile_role != 1
        or Marker.locus != "04000200"
        or Marker.coordinates_mm is not None
        or Label < 68
        or Label + 57 > len(Data)
        or Data.find(KEdgeLabel, Label + 1) != -1
        or Data[Label - 66 : Label - 64] != Data[Label - 40 : Label - 38]
        or not 0x8000 <= UnpackFrom("<H", Data, Label - 66)[0] < 0xFFFF
        or not LineLayout(Stream, Marker.offset + Label - 66)
        or Data[Label - 14 : Label] != bytes(14)
        or Data[Label + 12 : Label + 39]
        != bytes.fromhex("0400000000000000000000000000000000f03f0000000000000000")
        or Data[Label + 43 : Label + 57]
        != bytes.fromhex("00000000000000000000f0bf0000")
    ):
        return None
    First, Second = UnpackFrom("<HH", Data, Label + 39)
    if First == Second or max(First, Second) >= len(Points):
        return None
    if (
        not MatchesPoint(Points[First], Data, Label - 64)
        or not MatchesPoint(Points[Second], Data, Label - 38)
        or Points[First].coordinates_mm == Points[Second].coordinates_mm
    ):
        return None
    return (First, Second)


# counts separate point handles from segment identities even when object numbers repeat
def ProjectedEdges(
    Data: bytes, Markers: Sequence[NativeMarker], Start: int
) -> dict[int, tuple[int, int]]:
    if not Markers or Markers[0].offset < Start + 14:
        return {}
    Count = int(UnpackFrom("<I", Data, Markers[0].offset - 14)[0])
    if not 2 <= Count < len(Markers):
        return {}
    Size = int(UnpackFrom("<I", Data, Markers[Count].offset - 14)[0])
    if Size < 1 or Count + Size > len(Markers):
        return {}
    Points = Markers[:Count]
    return {
        Item.offset: Ends
        for Item in Markers[Count : Count + Size]
        if (Ends := ProjectedEnds(Item, Points, Data)) is not None
    }
