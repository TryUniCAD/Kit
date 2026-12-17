from collections.abc import Sequence
from dataclasses import replace as Replace
from math import hypot as Hypot, isclose as IsClose
from struct import unpack_from as Read

from convert.adapters.solidworks.Core.NativeDimension import NativeDimension
from convert.adapters.solidworks.Core.NativeMarker import NativeMarker
from convert.adapters.solidworks.Core.Records.NativeRule import NativeRule
from interchange.geometry.Models.GeometryCurves import CircleGeometry, LineGeometry
from interchange.geometry.Models.Sketch import ConstraintRef, SketchEntity


# the declared distance class establishes the stream-local line handle for the second operand
def LineCode(Data: bytes, End: int, *, Parallel: bool = False) -> int | None:
    Header = (
        bytes.fromhex("ffff01000800") + b"sgLLDist"
        if Parallel
        else bytes.fromhex("ffff01000d00") + b"sgPntLineDist"
    )
    Start = Data.find(Header, 0, End)
    if Start < 0 or Data.find(Header, Start + 1, End) >= 0:
        return None
    Body = Start + len(Header)
    if (
        Body + 12 > End
        or Data[Body : Body + 4] != bytes(4)
        or Data[Body + 8 : Body + 11] != bytes.fromhex("fffeff")
    ):
        return None
    Scalar = Body + 12 + 2 * Data[Body + 11] + 22
    if Scalar + 77 > End or Data[Scalar - 6 : Scalar] != bytes.fromhex("fffeff000000"):
        return None
    First, Second = Read("<H10xH", Data, Scalar + 43)
    if (
        not 0x8000 < First < 0xFFFF
        or not 0x8000 < Second < 0xFFFF
        or (First == Second) != Parallel
    ):
        return None
    if (
        Data[Scalar + 47 : Scalar + 55] != bytes.fromhex("ffffffff00000000")
        or Data[Scalar + 59 : Scalar + 67] != Data[Scalar + 47 : Scalar + 55]
    ):
        return None
    return int(Second)


# an independently addressed diameter identifies the circle table while the line count bounds its partner
def CenterDistances(
    Data: bytes,
    End: int,
    Markers: Sequence[NativeMarker],
    Circles: Sequence[NativeMarker],
    Dimensions: tuple[NativeDimension, ...],
) -> tuple[NativeDimension, ...]:
    if not Circles or not any(Item.CircleOffset is not None for Item in Dimensions):
        return Dimensions
    Code = LineCode(Data, End)
    if Code is None:
        return Dimensions
    Base = int(Read("<i", Data, Markers[0].offset - 14)[0])
    Count = len(Markers) - len(Circles) - Base
    if Count <= 0 or Read("<i", Data, Markers[Base].offset - 14)[0] != Count:
        return Dimensions
    Result: list[NativeDimension] = []
    for Item in Dimensions:
        Offset = Item.native_offset
        if (
            Item.kind != "length"
            or Item.native_role != "driving"
            or Item.AxisClass is not None
            or Item.SegmentIndices is not None
            or len(Item.operands) != 2
            or Offset is None
            or Offset < Circles[-1].offset + 82
            or Offset + 77 > End
        ):
            Result.append(Item)
            continue
        First, Second = Item.operands
        Owners = [
            Driver
            for Driver in Dimensions
            if Driver.CircleOffset is not None
            and Driver.operands[0].kind_code == First.kind_code
            and Driver.operands[0].entity_index == First.entity_index
        ]
        if (
            len(Owners) == 1
            and First.kind_code != Code
            and Second.kind_code == Code
            and 0 <= Second.entity_index < Count
            and First.offset == Offset + 43
            and Second.offset == Offset + 55
            and Item.native_value == Read("<d", Data, Offset)[0]
            and Data[Offset + 31 : Offset + 43]
            == bytes.fromhex("010000000200000000000000")
            and all(
                Read("<HHii", Data, Op.offset) == (Op.kind_code, Op.entity_index, -1, 0)
                for Op in Item.operands
            )
            and Data[Offset + 67 : Offset + 77] == bytes.fromhex("01000100010000000000")
        ):
            Item = Replace(
                Item,
                CircleOffset=Owners[0].CircleOffset,
                LineOffset=Markers[Base + Second.entity_index].offset,
                DriverSize=Owners[0].value_mm,
            )
        Result.append(Item)
    return tuple(Result)


# perpendicular distance and diameter must both agree before the neutral sketch acquires a center reference
def CenterRefs(
    Item: NativeDimension, Rule: NativeRule, Entities: Sequence[SketchEntity]
) -> list[ConstraintRef]:
    if (
        Rule.kind != "distance"
        or Item.value_mm is None
        or Item.DriverSize is None
        or Rule.references
        != tuple(f"native:{Op.kind_code:04x}:{Op.entity_index}" for Op in Item.operands)
    ):
        return []
    Owners = [
        (Entity.provenance.spans[0].offset, Entity)
        for Entity in Entities
        if Entity.provenance is not None and len(Entity.provenance.spans) == 1
    ]
    Curves = [Entity for Offset, Entity in Owners if Offset == Item.CircleOffset]
    Edges = [Entity for Offset, Entity in Owners if Offset == Item.LineOffset]
    if len(Curves) != 1 or len(Edges) != 1:
        return []
    Circle = Curves[0].geometry
    Line = Edges[0].geometry
    if not isinstance(Circle, CircleGeometry) or not isinstance(Line, LineGeometry):
        return []
    X = Line.end.x - Line.start.x
    Y = Line.end.y - Line.start.y
    Length = Hypot(X, Y)
    if not Length > 0 or not IsClose(
        Circle.radius * 2, Item.DriverSize, rel_tol=1e-10, abs_tol=1e-8
    ):
        return []
    Gap = (
        abs(X * (Circle.center.y - Line.start.y) - Y * (Circle.center.x - Line.start.x))
        / Length
    )
    if not IsClose(Gap, Item.value_mm, rel_tol=1e-10, abs_tol=1e-8):
        return []
    return [ConstraintRef(Curves[0].id, "center"), ConstraintRef(Edges[0].id)]
