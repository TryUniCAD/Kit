from collections.abc import Sequence
from dataclasses import replace as Replace
from math import hypot as Hypot, isclose as IsClose, isfinite as IsFinite
from struct import unpack_from as UnpackFrom

from convert.adapters.solidworks.Core.Dimensions.AngleOperands import (
    AngleCode,
    InlineLineCode,
    IsMatchingTurn,
)
from convert.adapters.solidworks.Core.Dimensions.CenterDistances import LineCode
from convert.adapters.solidworks.Core.NativeDimension import NativeDimension
from convert.adapters.solidworks.Core.NativeMarker import NativeMarker
from convert.adapters.solidworks.Core.Records.NativeRule import NativeRule
from interchange import Vector2 as VectorTwo
from interchange.geometry.Models.GeometryCurves import LineGeometry
from interchange.geometry.Models.Sketch import ConstraintRef, SketchEntity


# the chosen line class must agree with the independent angular declaration
def PairCodes(
    DataValue: bytes, EndOffset: int, Dimensions: tuple[NativeDimension, ...]
) -> tuple[int | None, int | None, int | None]:
    Parallel = LineCode(DataValue, EndOffset, Parallel=True)
    Other = LineCode(DataValue, EndOffset)
    ClassCode = Parallel if Parallel is not None else Other
    Angular = (
        AngleCode(DataValue, EndOffset)
        if any(DimensionValue.kind == "angle" for DimensionValue in Dimensions)
        else None
    )
    if ClassCode is None and Angular is not None:
        Codes = {
            Value
            for Value in (
                InlineLineCode(DataValue, EndOffset),
                LineCode(DataValue, len(DataValue)),
                LineCode(DataValue, len(DataValue), Parallel=True),
            )
            if Value is not None
        }
        if Codes == {Angular}:
            ClassCode = Angular
    if ClassCode is None or (Other is not None and Other != ClassCode):
        return None, Parallel, Angular
    return ClassCode, Parallel, Angular


# line slots start after the entire native point table including unpublished helper points
def LinePairDrivers(
    DataValue: bytes,
    Start: int,
    EndOffset: int,
    Markers: Sequence[NativeMarker],
    Dimensions: tuple[NativeDimension, ...],
) -> tuple[NativeDimension, ...]:
    if not Markers or Markers[0].offset < Start + 14:
        return Dimensions
    ClassCode, Parallel, Angular = PairCodes(DataValue, EndOffset, Dimensions)
    if ClassCode is None:
        return Dimensions
    BaseIndex = int(UnpackFrom("<i", DataValue, Markers[0].offset - 14)[0])
    if not 2 <= BaseIndex < len(Markers):
        return Dimensions
    Count = int(UnpackFrom("<i", DataValue, Markers[BaseIndex].offset - 14)[0])
    if not 2 <= Count <= len(Markers) - BaseIndex:
        return Dimensions
    Lines = Markers[BaseIndex : BaseIndex + Count]
    Result: list[NativeDimension] = []
    for DimensionValue in Dimensions:
        Offset = DimensionValue.native_offset
        Supplementary = (
            DimensionValue.kind == "angle"
            and Offset is not None
            and DataValue[Offset + 67 : Offset + 77]
            == bytes.fromhex("01000100030000000000")
        )
        if (
            (
                (DimensionValue.kind == "length" and Parallel is not None)
                or (DimensionValue.kind == "angle" and Angular == ClassCode)
            )
            and DimensionValue.native_role == "driving"
            and DimensionValue.SegmentIndices is None
            and DimensionValue.AxisClass is None
            and len(DimensionValue.operands) == 2
            and Offset is not None
            and Lines[-1].offset + 82 <= Offset <= EndOffset - 77
            and DimensionValue.native_value == UnpackFrom("<d", DataValue, Offset)[0]
            and DataValue[Offset + 31 : Offset + 43]
            == (
                bytes.fromhex("020000000200000000000000")
                if DimensionValue.kind == "angle"
                else bytes.fromhex("010000000200000000000000")
            )
            and (
                Supplementary
                or DataValue[Offset + 67 : Offset + 77]
                == bytes.fromhex("01000100010000000000")
            )
            and all(
                Operand.kind_code == ClassCode
                and Operand.offset == Offset + 43 + 12 * Index
                and UnpackFrom("<HHii", DataValue, Operand.offset)
                == (ClassCode, Operand.entity_index, -1, 0)
                for Index, Operand in enumerate(DimensionValue.operands)
            )
        ):
            Slots = tuple(Operand.entity_index for Operand in DimensionValue.operands)
            Offsets = tuple(
                Lines[SlotIndex].offset for SlotIndex in Slots if 0 <= SlotIndex < Count
            )
            Candidate = Replace(DimensionValue, Supplementary=Supplementary)
            if DimensionValue.kind != "angle" or (
                len(Offsets) == 2
                and HasCountedTurn(
                    tuple(Lines[SlotIndex] for SlotIndex in Slots),
                    Markers[:BaseIndex],
                    Candidate,
                )
            ):
                DimensionValue = Replace(Candidate, LinePairOffsets=Offsets)
        Result.append(DimensionValue)
    return tuple(Result)


# a counted angle can disambiguate point slots when helper points have different prefixes
def HasCountedTurn(
    Lines: Sequence[NativeMarker],
    Points: Sequence[NativeMarker],
    DimensionValue: NativeDimension,
) -> bool:
    if len(Lines) != 2 or DimensionValue.value_mm is None:
        return False
    PairValue: list[LineGeometry] = []
    for LineValue in Lines:
        Handles = LineValue.endpoint_indices
        if (
            Handles is None
            or LineValue.ProjectedHandles is not None
            or any(Index < 0 or Index >= len(Points) for Index in Handles)
        ):
            return False
        Start = Points[Handles[0]].coordinates_mm
        EndPoint = Points[Handles[1]].coordinates_mm
        if Start is None or EndPoint is None or Start == EndPoint:
            return False
        PairValue.append(LineGeometry(VectorTwo(*Start), VectorTwo(*EndPoint)))
    if DimensionValue.Supplementary:
        First, Second = Lines[0].endpoint_indices, Lines[1].endpoint_indices
        if (
            First is None
            or Second is None
            or (First[0] == Second[1]) == (First[1] == Second[0])
        ):
            return False
    return IsMatchingTurn(
        PairValue[0],
        PairValue[1],
        DimensionValue.native_value,
        DimensionValue.value_mm,
        DimensionValue.Supplementary,
    )


# both endpoints must lie at the same signed distance from a nondegenerate parallel line
def IsMatchingGap(First: LineGeometry, Second: LineGeometry, Distance: float) -> bool:
    FirstX = First.end.x - First.start.x
    FirstY = First.end.y - First.start.y
    SecondX = Second.end.x - Second.start.x
    SecondY = Second.end.y - Second.start.y
    Length = Hypot(FirstX, FirstY)
    Width = Hypot(SecondX, SecondY)
    if not all(IsFinite(Value) and Value > 0 for Value in (Length, Width, Distance)):
        return False
    if (
        not abs(
            (FirstX / Length) * (SecondY / Width)
            - (FirstY / Length) * (SecondX / Width)
        )
        <= 1e-10
    ):
        return False
    GapValues = tuple(
        (FirstX * (Point.y - First.start.y) - FirstY * (Point.x - First.start.x))
        / Length
        for Point in (Second.start, Second.end)
    )
    return GapValues[0] * GapValues[1] > 0 and all(
        IsClose(abs(GapValue), Distance, rel_tol=1e-10, abs_tol=1e-8)
        for GapValue in GapValues
    )


# native operand order is significant even if another pair has the same measured spacing
def LinePairRefs(
    DimensionValue: NativeDimension,
    RuleValue: NativeRule,
    Entities: Sequence[SketchEntity],
) -> list[ConstraintRef]:
    if (
        RuleValue.kind != "distance"
        or DimensionValue.value_mm is None
        or DimensionValue.LinePairOffsets is None
        or len(set(DimensionValue.LinePairOffsets)) != 2
        or RuleValue.references
        != tuple(
            f"native:{Operand.kind_code:04x}:{Operand.entity_index}"
            for Operand in DimensionValue.operands
        )
    ):
        return []
    PairValue: list[SketchEntity] = []
    for Offset in DimensionValue.LinePairOffsets:
        Matches = [
            Entity
            for Entity in Entities
            if Entity.provenance is not None
            and len(Entity.provenance.spans) == 1
            and Entity.provenance.spans[0].offset == Offset
        ]
        if len(Matches) != 1:
            return []
        PairValue.append(Matches[0])
    First, Second = PairValue[0].geometry, PairValue[1].geometry
    if (
        not isinstance(First, LineGeometry)
        or not isinstance(Second, LineGeometry)
        or not (
            IsMatchingTurn(
                First,
                Second,
                DimensionValue.native_value,
                DimensionValue.value_mm,
                DimensionValue.Supplementary,
            )
            if DimensionValue.kind == "angle"
            else IsMatchingGap(First, Second, DimensionValue.value_mm)
        )
    ):
        return []
    return [ConstraintRef(Entity.id) for Entity in PairValue]
