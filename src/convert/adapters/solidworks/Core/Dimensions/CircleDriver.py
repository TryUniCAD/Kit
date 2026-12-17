from collections.abc import Sequence
from dataclasses import replace as Replace
from struct import unpack_from as UnpackFrom

from convert.adapters.solidworks.Core.NativeDimension import NativeDimension
from convert.adapters.solidworks.Core.NativeMarker import NativeMarker


# point and line tables delimit the circle array independently of the object numbering
def CircleTable(
    DataValue: bytes, Markers: Sequence[NativeMarker], Start: int
) -> Sequence[NativeMarker]:
    if not Markers or Markers[0].offset < Start + 14:
        return ()
    Points = int(UnpackFrom("<i", DataValue, Markers[0].offset - 14)[0])
    if not 2 <= Points < len(Markers):
        return ()
    Boundary = Markers[Points].offset
    Lines = int(UnpackFrom("<i", DataValue, Boundary - 14)[0])
    if Boundary >= Start + 18 and DataValue[Boundary - 18 : Boundary - 14] == bytes(4):
        Lines = 0
    if not 0 <= Lines < len(Markers) - Points:
        return ()
    Circles = Markers[Points + Lines :]
    if UnpackFrom("<i", DataValue, Circles[0].offset - 14)[0] != len(Circles):
        return ()
    for Index, CircleValue in enumerate(Circles):
        Handles = CircleValue.endpoint_indices
        if (
            Handles is None
            or Handles[0] != Handles[1]
            or not 0 <= Handles[0] < Points
            or CircleValue.length < 82
            or CircleValue.data[70:82] != bytes.fromhex("0000000000000000f0bf0100")
            or (Index and CircleValue.offset != Circles[Index - 1].offset + 112)
        ):
            return ()
    return Circles


# the short driving diameter layout stores a class handle and zero based arc slot after the scalar
def CircleDriver(
    DataValue: bytes,
    EndOffset: int,
    Circles: Sequence[NativeMarker],
    Dimension: NativeDimension,
) -> NativeDimension:
    Offset = Dimension.native_offset
    if (
        not Circles
        or Dimension.kind != "diameter"
        or Dimension.native_role != "driving"
        or "<MOD-DIAM>" not in Dimension.source_text
        or len(Dimension.operands) != 1
        or Offset is None
        or Offset < Circles[-1].offset + 82
        or Offset + 51 > min(EndOffset, len(DataValue))
        or Dimension.native_value != UnpackFrom("<d", DataValue, Offset)[0]
    ):
        return Dimension
    Operand = Dimension.operands[0]
    if (
        Operand.offset != Offset + 43
        or not 0x8000 < Operand.kind_code < 0xFFFF
        or not 0 <= Operand.entity_index < len(Circles)
        or UnpackFrom("<HHi", DataValue, Operand.offset)
        != (Operand.kind_code, Operand.entity_index, -1)
    ):
        return Dimension
    return Replace(Dimension, CircleOffset=Circles[Operand.entity_index].offset)
