from collections.abc import Sequence
from dataclasses import replace as Replace
from math import hypot as Hypot, isclose as IsClose
from struct import unpack_from as UnpackFrom

from convert.adapters.solidworks.Container.Format import KSerializedStringMarker
from convert.adapters.solidworks.Core.NativeDimension import NativeDimension
from convert.adapters.solidworks.Core.NativeMarker import NativeMarker
from convert.adapters.solidworks.Core.Records.NativeRule import NativeRule
from interchange.geometry.Models.GeometryCurves import CircleGeometry, LineGeometry
from interchange.geometry.Models.Sketch import ConstraintRef, SketchEntity


# the declared distance class establishes the stream local line handle for the second operand
def LineCode(DataValue: bytes, EndOffset: int, *, Parallel: bool = False) -> int | None:
    Header = (
        bytes.fromhex("ffff01000800") + b"sgLLDist"
        if Parallel
        else bytes.fromhex("ffff01000d00") + b"sgPntLineDist"
    )
    Start = DataValue.find(Header, 0, EndOffset)
    if Start < 0 or DataValue.find(Header, Start + 1, EndOffset) >= 0:
        return None
    BodyStart = Start + len(Header)
    if (
        BodyStart + 12 > EndOffset
        or DataValue[BodyStart : BodyStart + 4] != bytes(4)
        or DataValue[BodyStart + 8 : BodyStart + 11] != KSerializedStringMarker
    ):
        return None
    Scalar = BodyStart + 12 + 2 * DataValue[BodyStart + 11] + 22
    if Scalar + 77 > EndOffset or DataValue[Scalar - 6 : Scalar] != bytes.fromhex(
        "fffeff000000"
    ):
        return None
    First, Second = UnpackFrom("<H10xH", DataValue, Scalar + 43)
    if (
        not 0x8000 < First < 0xFFFF
        or not 0x8000 < Second < 0xFFFF
        or (First == Second) != Parallel
    ):
        return None
    if (
        DataValue[Scalar + 47 : Scalar + 55] != bytes.fromhex("ffffffff00000000")
        or DataValue[Scalar + 59 : Scalar + 67] != DataValue[Scalar + 47 : Scalar + 55]
    ):
        return None
    return int(Second)


# an independently addressed diameter identifies the circle table while the line count bounds its partner
def CenterDistances(
    DataValue: bytes,
    EndOffset: int,
    Markers: Sequence[NativeMarker],
    Circles: Sequence[NativeMarker],
    Dimensions: tuple[NativeDimension, ...],
) -> tuple[NativeDimension, ...]:
    if not Circles or not any(
        DimensionValue.CircleOffset is not None for DimensionValue in Dimensions
    ):
        return Dimensions
    ClassCode = LineCode(DataValue, EndOffset)
    if ClassCode is None:
        return Dimensions
    BaseIndex = int(UnpackFrom("<i", DataValue, Markers[0].offset - 14)[0])
    Count = len(Markers) - len(Circles) - BaseIndex
    if (
        Count <= 0
        or UnpackFrom("<i", DataValue, Markers[BaseIndex].offset - 14)[0] != Count
    ):
        return Dimensions
    Result: list[NativeDimension] = []
    for DimensionValue in Dimensions:
        Offset = DimensionValue.native_offset
        if (
            DimensionValue.kind != "length"
            or DimensionValue.native_role != "driving"
            or DimensionValue.AxisClass is not None
            or DimensionValue.SegmentIndices is not None
            or len(DimensionValue.operands) != 2
            or Offset is None
            or Offset < Circles[-1].offset + 82
            or Offset + 77 > EndOffset
        ):
            Result.append(DimensionValue)
            continue
        First, Second = DimensionValue.operands
        Owners = [
            Driver
            for Driver in Dimensions
            if Driver.CircleOffset is not None
            and Driver.operands[0].kind_code == First.kind_code
            and Driver.operands[0].entity_index == First.entity_index
        ]
        if (
            len(Owners) == 1
            and First.kind_code != ClassCode
            and Second.kind_code == ClassCode
            and 0 <= Second.entity_index < Count
            and First.offset == Offset + 43
            and Second.offset == Offset + 55
            and DimensionValue.native_value == UnpackFrom("<d", DataValue, Offset)[0]
            and DataValue[Offset + 31 : Offset + 43]
            == bytes.fromhex("010000000200000000000000")
            and all(
                UnpackFrom("<HHii", DataValue, Operand.offset)
                == (Operand.kind_code, Operand.entity_index, -1, 0)
                for Operand in DimensionValue.operands
            )
            and DataValue[Offset + 67 : Offset + 77]
            == bytes.fromhex("01000100010000000000")
        ):
            DimensionValue = Replace(
                DimensionValue,
                CircleOffset=Owners[0].CircleOffset,
                LineOffset=Markers[BaseIndex + Second.entity_index].offset,
                DriverSize=Owners[0].value_mm,
            )
        Result.append(DimensionValue)
    return tuple(Result)


# perpendicular distance and diameter must both agree before the neutral sketch acquires a center reference
def CenterRefs(
    DimensionValue: NativeDimension,
    RuleValue: NativeRule,
    Entities: Sequence[SketchEntity],
) -> list[ConstraintRef]:
    if (
        RuleValue.kind != "distance"
        or DimensionValue.value_mm is None
        or DimensionValue.DriverSize is None
        or RuleValue.references
        != tuple(
            f"native:{Operand.kind_code:04x}:{Operand.entity_index}"
            for Operand in DimensionValue.operands
        )
    ):
        return []
    Owners = [
        (Entity.provenance.spans[0].offset, Entity)
        for Entity in Entities
        if Entity.provenance is not None and len(Entity.provenance.spans) == 1
    ]
    Curves = [
        Entity for Offset, Entity in Owners if Offset == DimensionValue.CircleOffset
    ]
    Edges = [Entity for Offset, Entity in Owners if Offset == DimensionValue.LineOffset]
    if len(Curves) != 1 or len(Edges) != 1:
        return []
    Circle = Curves[0].geometry
    LineValue = Edges[0].geometry
    if not isinstance(Circle, CircleGeometry) or not isinstance(
        LineValue, LineGeometry
    ):
        return []
    DeltaX = LineValue.end.x - LineValue.start.x
    DeltaY = LineValue.end.y - LineValue.start.y
    Length = Hypot(DeltaX, DeltaY)
    if not Length > 0 or not IsClose(
        Circle.radius * 2, DimensionValue.DriverSize, rel_tol=1e-10, abs_tol=1e-8
    ):
        return []
    GapValue = (
        abs(
            DeltaX * (Circle.center.y - LineValue.start.y)
            - DeltaY * (Circle.center.x - LineValue.start.x)
        )
        / Length
    )
    if not IsClose(GapValue, DimensionValue.value_mm, rel_tol=1e-10, abs_tol=1e-8):
        return []
    return [ConstraintRef(Curves[0].id, "center"), ConstraintRef(Edges[0].id)]
