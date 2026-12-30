from collections.abc import Sequence

from convert.adapters.solidworks.Container.Archive import KClassRefKind, ReadTag
from convert.adapters.solidworks.Container.ArchiveCursor import ArchiveCursor
from convert.adapters.solidworks.Core.NativeMarker import NativeMarker
from convert.adapters.solidworks.Core.NativeOperand import NativeOperand
from convert.adapters.solidworks.Sketch.CircularMembers import CircularCursor
from convert.adapters.solidworks.Sketch.CircularRecords import CircularPoint
from convert.adapters.solidworks.Sketch.Members import ReadPointMut


# matching declarations seed the circular point archive with the saved class slots
def ArcCursor(
    DataValue: bytes, Markers: Sequence[NativeMarker], Operand: NativeOperand
) -> CircularCursor | None:
    Center, SeamMarker = Markers[:2]
    ArcValue = Markers[-1]
    Length, NameTag, Handle = (
        ReadTag(DataValue, Position)
        for Position in (ArcValue.offset + 157, ArcValue.offset + 159, Operand.offset)
    )
    if (
        any(
            TagValue.kind != KClassRefKind or TagValue.size != 2 or TagValue.index == 0
            for TagValue in (Length, NameTag, Handle)
        )
        or len({Length.index, NameTag.index, Handle.index}) != 3
    ):
        return None
    if not DataValue.startswith(
        b"\xff\xff\x01\x00\x0b\x00sgArcHandle", SeamMarker.offset + 86
    ) or not DataValue.startswith(
        b"\xff\xff\x01\x00\x0b\x00sgCircleDim", ArcValue.offset + 136
    ):
        return None
    return CircularCursor(
        ArchiveCursor(
            DataValue,
            Center.offset - 14,
            Handle.index,
            {Length.index: "moLengthParameter_c", NameTag.index: "moNodeName_c"},
            {},
        )
    )


# typed points must corroborate the counted circle center and seam identities
def ReadArcPairMut(
    Cursor: CircularCursor, Markers: Sequence[NativeMarker]
) -> list[CircularPoint] | None:
    Center, SeamMarker = Markers[:2]
    if Cursor.ReadCount() != len(Markers) - 1:
        return None
    Points: list[CircularPoint] = []
    for SlotIndex, PointMarker in enumerate((Center, SeamMarker)):
        Begin = Cursor.Offset
        Earlier = set(Cursor.Handles)
        Identity, Tally, PointValue = ReadPointMut(Cursor)
        if (
            PointValue != PointMarker.coordinates_metres
            or Identity != PointMarker.object_index
            or Identity <= 0
            or Tally != PointMarker.native_kind
            or Cursor.Offset != Markers[SlotIndex + 1].offset - 10
        ):
            return None
        Points.append(
            {
                "slot": SlotIndex,
                "id": Identity,
                "references": Tally,
                "xy_m": PointValue,
                "span": [Begin, Cursor.Offset],
                "arc_adjacency": sorted(Cursor.Handles.keys() - Earlier),
            }
        )
    if Center.object_index == SeamMarker.object_index or Cursor.PointReferences:
        return None
    return Points
