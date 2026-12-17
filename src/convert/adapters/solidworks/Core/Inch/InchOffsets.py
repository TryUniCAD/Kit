from collections.abc import Mapping
from dataclasses import replace as Replace
from math import isclose as IsClose
from struct import unpack_from as UnpackFrom

from convert.adapters.solidworks.Core.Inch.BindInch import BindInch
from convert.adapters.solidworks.Core.NativeDimension import NativeDimension
from convert.adapters.solidworks.Core.NativeMarker import NativeMarker
from convert.adapters.solidworks.Core.NativeScalar import NativeScalar


# historical display records cannot select a driver by the rounded measurement alone
def OffsetDriver(
    Dimension: NativeDimension,
    Group: tuple[NativeScalar, ...],
    Decimals: int | None,
) -> NativeDimension | None:
    if (
        Dimension.kind != "length"
        or Dimension.inch_display_value is None
        or Dimension.native_offset is not None
        or len(Group) < 2
    ):
        return None
    Driver = Group[-1]
    if (
        Driver.role != "driving"
        or Driver.object_id is None
        or len(Driver.operands) != 2
    ):
        return None
    for Index, Prior in enumerate(Group[:-1]):
        if (
            Prior.role != "display"
            or Prior.object_id != Driver.object_id - len(Group) + Index + 1
            or Prior.name != Dimension.name
            or len(Prior.operands) != 2
            or Prior.operands[-1].offset >= Group[Index + 1].name_offset
        ):
            return None
    if Driver.name != Dimension.name or any(
        Left.kind_code != Right.kind_code or Left.entity_index != Right.entity_index
        for Left, Right in zip(Group[-2].operands, Driver.operands, strict=True)
    ):
        return None
    First, Second = Driver.operands
    if First.kind_code != Second.kind_code or not 0x8000 <= First.kind_code < 0xFFFF:
        return None
    Bound = BindInch(Dimension, {Dimension.name: (Driver,)}, Decimals)
    return Bound if Bound.value_mm is not None and Bound.value_mm > 0 else None


# a contour edge or construction line must have two distinct coordinate owners before the segment array
def ParallelPosition(
    Markers: tuple[NativeMarker, ...], Start: int, Index: int, Axis: int
) -> float | None:
    Segment = Markers[Start + Index]
    Ends = Segment.endpoint_indices
    if (
        Ends is None
        or min(Ends) < 0
        or max(Ends) >= Start
        or Segment.locus != "04000200"
        or Segment.length not in (92, 104)
    ):
        return None
    Point = Markers[Ends[0]].coordinates_mm
    Other = Markers[Ends[1]].coordinates_mm
    if Point is None or Other is None or Point == Other or Point[Axis] != Other[Axis]:
        return None
    return Point[Axis]


# two opposite edges and one common datum distinguish equal offset values without assigning by order
def InchOffsets(
    Data: bytes,
    Markers: tuple[NativeMarker, ...],
    Edges: tuple[int, ...],
    Dimensions: tuple[NativeDimension, ...],
    Groups: Mapping[str, tuple[NativeScalar, ...]],
    Decimals: int | None,
) -> tuple[NativeDimension, ...]:
    if (
        len(Edges) != 4
        or len(Dimensions) != 2
        or Dimensions[0].name == Dimensions[1].name
    ):
        return Dimensions
    One, Two = (
        OffsetDriver(Item, Groups.get(Item.name, ()), Decimals) for Item in Dimensions
    )
    if One is None or Two is None or One.value_mm is None or Two.value_mm is None:
        return Dimensions
    Left, Datum = One.operands
    Right, Other = Two.operands
    if Datum.kind_code != Other.kind_code or Datum.entity_index != Other.entity_index:
        return Dimensions
    A, B, C = Left.entity_index, Right.entity_index, Datum.entity_index
    if min(A, B, C) < 0 or len({A, B, C}) != 3:
        return Dimensions
    Matches: list[int] = []
    for Start, Marker in enumerate(Markers):
        if Marker.offset < 14 or Marker.endpoint_indices is None:
            continue
        Count = int(UnpackFrom("<I", Data, Marker.offset - 14)[0])
        if Count <= max(A, B, C) or Start + Count > len(Markers):
            continue
        Table = Markers[Start : Start + Count]
        if not all(
            Row.endpoint_indices and max(Row.endpoint_indices) < Start for Row in Table
        ):
            continue
        if (
            not set(Edges).issubset({Row.offset for Row in Table})
            or Table[A].offset not in Edges
            or Table[B].offset not in Edges
            or Table[C].offset in Edges
            or Table[C].profile_role != 2
            or Table[C].native_kind != 4
            or Table[A].profile_role != 1
            or Table[B].profile_role != 1
            or (Edges.index(Table[A].offset) - Edges.index(Table[B].offset)) % 4 != 2
        ):
            continue
        for Axis in (0, 1):
            X, Y, Origin = (
                ParallelPosition(Markers, Start, I, Axis) for I in (A, B, C)
            )
            if (
                X is None
                or Y is None
                or Origin is None
                or not min(X, Y) < Origin < max(X, Y)
            ):
                continue
            if IsClose(
                abs(X - Origin), One.value_mm, rel_tol=1e-9, abs_tol=1e-9
            ) and IsClose(abs(Y - Origin), Two.value_mm, rel_tol=1e-9, abs_tol=1e-9):
                Matches.append(Start)
    if len(Matches) != 1:
        return Dimensions
    Base = Matches[0]
    return (
        Replace(One, SegmentIndices=(Base + A, Base + C)),
        Replace(Two, SegmentIndices=(Base + B, Base + C)),
    )
