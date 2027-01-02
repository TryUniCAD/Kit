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
        LeftOperand.kind_code != Right.kind_code
        or LeftOperand.entity_index != Right.entity_index
        for LeftOperand, Right in zip(Group[-2].operands, Driver.operands, strict=True)
    ):
        return None
    First, Second = Driver.operands
    if First.kind_code != Second.kind_code or not 0x8000 <= First.kind_code < 0xFFFF:
        return None
    Bound = BindInch(Dimension, {Dimension.name: (Driver,)}, Decimals)
    return Bound if Bound.value_mm is not None and Bound.value_mm > 0 else None


# a contour edge or construction line must have two distinct coordinate owners before the segment array
def ParallelCoord(
    Markers: tuple[NativeMarker, ...], Start: int, Index: int, AxisIndex: int
) -> float | None:
    Segment = Markers[Start + Index]
    Endpoints = Segment.endpoint_indices
    if (
        Endpoints is None
        or min(Endpoints) < 0
        or max(Endpoints) >= Start
        or Segment.locus != "04000200"
        or Segment.length not in (92, 104)
    ):
        return None
    Point = Markers[Endpoints[0]].coordinates_mm
    Other = Markers[Endpoints[1]].coordinates_mm
    if (
        Point is None
        or Other is None
        or Point == Other
        or Point[AxisIndex] != Other[AxisIndex]
    ):
        return None
    return Point[AxisIndex]


# counted segment tables must place both opposing edges around the same datum
def OffsetTables(
    DataValue: bytes,
    Markers: tuple[NativeMarker, ...],
    Edges: tuple[int, ...],
    Slots: tuple[int, int, int],
    Distances: tuple[float, float],
) -> list[int]:
    LeftIndex, RightIndex, DatumIndex = Slots
    FirstDistance, SecondDistance = Distances
    Matches: list[int] = []
    for Start, Marker in enumerate(Markers):
        if Marker.offset < 14 or Marker.endpoint_indices is None:
            continue
        Count = int(UnpackFrom("<I", DataValue, Marker.offset - 14)[0])
        if Count <= max(LeftIndex, RightIndex, DatumIndex) or Start + Count > len(
            Markers
        ):
            continue
        Table = Markers[Start : Start + Count]
        if not all(
            TableMarker.endpoint_indices and max(TableMarker.endpoint_indices) < Start
            for TableMarker in Table
        ):
            continue
        if (
            not set(Edges).issubset({TableMarker.offset for TableMarker in Table})
            or Table[LeftIndex].offset not in Edges
            or Table[RightIndex].offset not in Edges
            or Table[DatumIndex].offset in Edges
            or Table[DatumIndex].profile_role != 2
            or Table[DatumIndex].native_kind != 4
            or Table[LeftIndex].profile_role != 1
            or Table[RightIndex].profile_role != 1
            or (
                Edges.index(Table[LeftIndex].offset)
                - Edges.index(Table[RightIndex].offset)
            )
            % 4
            != 2
        ):
            continue
        for AxisIndex in (0, 1):
            LeftCoord, RightCoord, Origin = (
                ParallelCoord(Markers, Start, SegmentIndex, AxisIndex)
                for SegmentIndex in (LeftIndex, RightIndex, DatumIndex)
            )
            if (
                LeftCoord is None
                or RightCoord is None
                or Origin is None
                or not min(LeftCoord, RightCoord) < Origin < max(LeftCoord, RightCoord)
            ):
                continue
            if IsClose(
                abs(LeftCoord - Origin), FirstDistance, rel_tol=1e-9, abs_tol=1e-9
            ) and IsClose(
                abs(RightCoord - Origin), SecondDistance, rel_tol=1e-9, abs_tol=1e-9
            ):
                Matches.append(Start)
    return Matches


# two opposite edges and one common datum distinguish equal offset values without assigning by order
def InchOffsets(
    DataValue: bytes,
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
    FirstDriver, SecondDriver = (
        OffsetDriver(DimensionValue, Groups.get(DimensionValue.name, ()), Decimals)
        for DimensionValue in Dimensions
    )
    if (
        FirstDriver is None
        or SecondDriver is None
        or FirstDriver.value_mm is None
        or SecondDriver.value_mm is None
    ):
        return Dimensions
    LeftOperand, Datum = FirstDriver.operands
    Right, Other = SecondDriver.operands
    if Datum.kind_code != Other.kind_code or Datum.entity_index != Other.entity_index:
        return Dimensions
    LeftIndex, RightIndex, DatumIndex = (
        LeftOperand.entity_index,
        Right.entity_index,
        Datum.entity_index,
    )
    if (
        min(LeftIndex, RightIndex, DatumIndex) < 0
        or len({LeftIndex, RightIndex, DatumIndex}) != 3
    ):
        return Dimensions
    Matches = OffsetTables(
        DataValue,
        Markers,
        Edges,
        (LeftIndex, RightIndex, DatumIndex),
        (FirstDriver.value_mm, SecondDriver.value_mm),
    )
    if len(Matches) != 1:
        return Dimensions
    BaseIndex = Matches[0]
    return (
        Replace(
            FirstDriver, SegmentIndices=(BaseIndex + LeftIndex, BaseIndex + DatumIndex)
        ),
        Replace(
            SecondDriver,
            SegmentIndices=(BaseIndex + RightIndex, BaseIndex + DatumIndex),
        ),
    )
