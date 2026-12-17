from collections.abc import Sequence
from struct import unpack_from as UnpackFrom
from math import isclose as IsClose

from convert.adapters.solidworks.Container.Archive import (
    ArchiveError,
    KClassRefKind,
    ReadTag,
)
from convert.adapters.solidworks.Container.ArchiveCursor import ArchiveCursor
from convert.adapters.solidworks.Core.Dimensions.RoundedDiameter import RoundedDiameter
from convert.adapters.solidworks.Core.Inch.BindInch import BindInch
from convert.adapters.solidworks.Core.LinearDisplay import LinearDisplay
from convert.adapters.solidworks.Core.NativeDimension import NativeDimension
from convert.adapters.solidworks.Core.NativeMarker import NativeMarker
from convert.adapters.solidworks.Core.NativeScalar import NativeScalar
from convert.adapters.solidworks.Sketch.CircularMembers import (
    CircularCursor,
    ReadCircle,
    ReadDiameter,
)
from convert.adapters.solidworks.Sketch.CircularRecords import CircularPoint
from convert.adapters.solidworks.Sketch.Members import ReadPointMut


# the later compact record repeats the arc reference between a paired group and an empty tail
def RepeatedArc(Data: bytes, Start: int, End: int, Token: int) -> bool:
    Tail = b"\xff" * 4 + bytes(34) + b"\x01\x00\x00\x00\x01\x00\x00\x00"
    Cursor = Start + 14
    Found: list[int] = []
    while (Pos := Data.find(Tail, Cursor, End)) >= 0:
        First, Count, Group, Second, Size, Code, Slot = UnpackFrom(
            "<7H", Data, Pos - 14
        )
        if (
            First == Second
            and Count == Size == 1
            and Slot == 0
            and len({First, Group, Code}) == 3
            and all(0x8000 < Tag < 0xFFFF for Tag in (First, Group, Code))
        ):
            Found.append(Code)
        Cursor = Pos + 1
    return Found == [Token]


# the optional point and external proxy separate the seam from its counted arc
def CountedArc(
    Data: bytes,
    Start: int,
    End: int,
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
    Center, Seam = Markers[:2]
    Arc = Markers[-1]
    if (
        (Center.length, Seam.length) != (142, 167)
        or Center.offset < Start + 14
        or Arc.offset + 170 > End
        or Markers[-2].length != 395
        or (len(Markers) == 5 and Markers[2].length != 142)
    ):
        return None
    Choices = [
        D
        for D in Dimensions
        if D.kind == "diameter" and D.source_text.startswith("<MOD-DIAM>")
    ]
    if len(Choices) != 1:
        return None
    Target = Choices[0]
    Named = [S for S in Scalars if S.name == Target.name]
    Drivers = [S for S in Named if S.role == "driving" and len(S.operands) == 1]
    if len(Drivers) != 1 or sum(D.name == Target.name for D in Dimensions) != 1:
        return None
    Driver = Drivers[0]
    if Driver.object_id is None or any(
        S is not Driver
        and (S.role != "native" or S.operands or S.object_id == Driver.object_id)
        for S in Named
    ):
        return None
    Operand = Driver.operands[0]
    if (
        Operand.entity_index != 0
        or Operand.offset != Driver.value_offset + 44
        or not Arc.offset < Operand.offset < End
    ):
        return None
    try:
        Length, Node, Handle = (
            ReadTag(Data, Pos)
            for Pos in (Arc.offset + 157, Arc.offset + 159, Operand.offset)
        )
        if (
            any(
                T.kind != KClassRefKind or T.size != 2 or T.index == 0
                for T in (Length, Node, Handle)
            )
            or len({Length.index, Node.index, Handle.index}) != 3
        ):
            return None
        if not Data.startswith(
            b"\xff\xff\x01\x00\x0b\x00sgArcHandle", Seam.offset + 86
        ) or not Data.startswith(
            b"\xff\xff\x01\x00\x0b\x00sgCircleDim", Arc.offset + 136
        ):
            return None
        Cursor = CircularCursor(
            ArchiveCursor(
                Data,
                Center.offset - 14,
                Handle.index,
                {Length.index: "moLengthParameter_c", Node.index: "moNodeName_c"},
                {},
            )
        )
        if Cursor.ReadCount() != len(Markers) - 1:
            return None
        Points: list[CircularPoint] = []
        for Slot, Item in enumerate((Center, Seam)):
            Begin = Cursor.Offset
            Earlier = set(Cursor.Handles)
            Identity, Tally, XY = ReadPointMut(Cursor)
            if (
                XY != Item.coordinates_metres
                or Identity != Item.object_index
                or Identity <= 0
                or Tally != Item.native_kind
                or Cursor.Offset != Markers[Slot + 1].offset - 10
            ):
                return None
            Points.append(
                {
                    "slot": Slot,
                    "id": Identity,
                    "references": Tally,
                    "xy_m": XY,
                    "span": [Begin, Cursor.Offset],
                    "arc_adjacency": sorted(Cursor.Handles.keys() - Earlier),
                }
            )
        if Center.object_index == Seam.object_index or Cursor.PointReferences:
            return None
        Cursor.Offset = Arc.offset - 26
        Circle = ReadCircle(Cursor, Points)
        if (
            Circle["center_slot"] != 0
            or Circle["seam_slot"] != 1
            or Circle["native_id"] != Arc.object_index
            or Cursor.Offset != Arc.offset + 102
        ):
            return None
        Record = ReadDiameter(Cursor, Circle)
        if (
            Cursor.Offset > End
            or not RepeatedArc(Data, Cursor.Offset, End, Operand.kind_code)
            or Record["parameter_name"] != Target.name
            or Record["native_id"] != Driver.object_id
            or Record["parameter_offset"] != Driver.value_offset
            or Record["diameter_m"] != Driver.value
            or not IsClose(Driver.value, 2 * Circle["radial_metres"], rel_tol=1e-12)
        ):
            return None
    except ArchiveError:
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
