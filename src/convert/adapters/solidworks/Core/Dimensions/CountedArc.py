from collections.abc import Sequence
from struct import unpack_from as UnpackFrom
from math import isclose as IsClose

from convert.adapters.solidworks.Container.Archive import ArchiveError
from convert.adapters.solidworks.Core.Dimensions.CountedArcPoints import (
    ArcCursor,
    ReadArcPairMut,
)
from convert.adapters.solidworks.Core.Dimensions.RoundedDiameter import RoundedDiameter
from convert.adapters.solidworks.Core.Inch.BindInch import BindInch
from convert.adapters.solidworks.Core.LinearDisplay import LinearDisplay
from convert.adapters.solidworks.Core.NativeDimension import NativeDimension
from convert.adapters.solidworks.Core.NativeMarker import NativeMarker
from convert.adapters.solidworks.Core.NativeScalar import NativeScalar
from convert.adapters.solidworks.Sketch.CircularMembers import (
    ReadCircle,
    ReadDiameter,
)


# the later compact record repeats the arc reference between a paired group and an empty tail
def HasRepeatedArc(DataValue: bytes, Start: int, EndOffset: int, Token: int) -> bool:
    TailMarker = b"\xff" * 4 + bytes(34) + b"\x01\x00\x00\x00\x01\x00\x00\x00"
    Cursor = Start + 14
    Found: list[int] = []
    while (Position := DataValue.find(TailMarker, Cursor, EndOffset)) >= 0:
        First, Count, Group, Second, GroupSize, ClassCode, SlotIndex = UnpackFrom(
            "<7H", DataValue, Position - 14
        )
        if (
            First == Second
            and Count == GroupSize == 1
            and SlotIndex == 0
            and len({First, Group, ClassCode}) == 3
            and all(
                0x8000 < TagValue < 0xFFFF for TagValue in (First, Group, ClassCode)
            )
        ):
            Found.append(ClassCode)
        Cursor = Position + 1
    return Found == [Token]


# the named diameter needs one independent driving scalar
def ArcDriver(
    Dimensions: tuple[NativeDimension, ...], Scalars: tuple[NativeScalar, ...]
) -> tuple[NativeDimension, NativeScalar] | None:
    Choices = [
        DimensionValue
        for DimensionValue in Dimensions
        if DimensionValue.kind == "diameter"
        and DimensionValue.source_text.startswith("<MOD-DIAM>")
    ]
    if len(Choices) != 1:
        return None
    Target = Choices[0]
    Named = [ScalarValue for ScalarValue in Scalars if ScalarValue.name == Target.name]
    Drivers = [
        ScalarValue
        for ScalarValue in Named
        if ScalarValue.role == "driving" and len(ScalarValue.operands) == 1
    ]
    if (
        len(Drivers) != 1
        or sum(DimensionValue.name == Target.name for DimensionValue in Dimensions) != 1
    ):
        return None
    Driver = Drivers[0]
    if Driver.object_id is None or any(
        ScalarValue is not Driver
        and (
            ScalarValue.role != "native"
            or ScalarValue.operands
            or ScalarValue.object_id == Driver.object_id
        )
        for ScalarValue in Named
    ):
        return None
    return Target, Driver


# the typed circle and diameter records must corroborate the selected driver
def IsArcProven(
    DataValue: bytes,
    EndOffset: int,
    Markers: Sequence[NativeMarker],
    Target: NativeDimension,
    Driver: NativeScalar,
) -> bool:
    ArcValue = Markers[-1]
    Operand = Driver.operands[0]
    if (
        Operand.entity_index != 0
        or Operand.offset != Driver.value_offset + 44
        or not ArcValue.offset < Operand.offset < EndOffset
    ):
        return False
    try:
        Cursor = ArcCursor(DataValue, Markers, Operand)
        if Cursor is None:
            return False
        Points = ReadArcPairMut(Cursor, Markers)
        if Points is None:
            return False
        Cursor.Offset = ArcValue.offset - 26
        Circle = ReadCircle(Cursor, Points)
        if (
            Circle["center_slot"] != 0
            or Circle["seam_slot"] != 1
            or Circle["native_id"] != ArcValue.object_index
            or Cursor.Offset != ArcValue.offset + 102
        ):
            return False
        Record = ReadDiameter(Cursor, Circle)
        if (
            Cursor.Offset > EndOffset
            or not HasRepeatedArc(
                DataValue, Cursor.Offset, EndOffset, Operand.kind_code
            )
            or Record["parameter_name"] != Target.name
            or Record["native_id"] != Driver.object_id
            or Record["parameter_offset"] != Driver.value_offset
            or Record["diameter_m"] != Driver.value
            or not IsClose(Driver.value, 2 * Circle["radial_metres"], rel_tol=1e-12)
        ):
            return False
    except ArchiveError:
        return False
    return True


# the optional point and external proxy separate the seam from its counted arc
def CountedArc(
    DataValue: bytes,
    Start: int,
    EndOffset: int,
    Markers: Sequence[NativeMarker],
    Dimensions: tuple[NativeDimension, ...],
    Scalars: tuple[NativeScalar, ...],
    Display: LinearDisplay | None,
) -> NativeDimension | None:
    if (
        len(Markers) not in (4, 5)
        or Display is None
        or Display.UnitName not in ("mm", "in")
    ):
        return None
    Center, SeamMarker = Markers[:2]
    ArcValue = Markers[-1]
    if (
        (Center.length, SeamMarker.length) != (142, 167)
        or Center.offset < Start + 14
        or ArcValue.offset + 170 > EndOffset
        or Markers[-2].length != 395
        or (len(Markers) == 5 and Markers[2].length != 142)
    ):
        return None
    Selection = ArcDriver(Dimensions, Scalars)
    if Selection is None:
        return None
    Target, Driver = Selection
    if not IsArcProven(DataValue, EndOffset, Markers, Target, Driver):
        return None
    if Display.UnitName == "in":
        Bound = BindInch(Target, {Target.name: (Driver,)}, Display.Decimals)
    else:
        Bound = RoundedDiameter(Target, (Driver,), Display) or Target
    if (
        Bound.native_offset != Driver.value_offset
        or Bound.value_mm is None
        or not IsClose(Bound.value_mm, Driver.value * 1000, rel_tol=1e-12)
    ):
        return None
    return Bound
