from collections.abc import Sequence
from dataclasses import replace as Replace
from math import hypot as Hypot, isclose as IsClose, isfinite as IsFinite
from struct import unpack_from as Read

from convert.adapters.solidworks.Core.Dimensions.AngleOperands import (
    AngleCode,
    InlineLineCode,
    MatchesTurn,
)
from convert.adapters.solidworks.Core.Dimensions.CenterDistances import LineCode
from convert.adapters.solidworks.Core.NativeDimension import NativeDimension
from convert.adapters.solidworks.Core.NativeMarker import NativeMarker
from convert.adapters.solidworks.Core.Records.NativeRule import NativeRule
from interchange import Vector2 as VectorTwo
from interchange.geometry.Models.GeometryCurves import LineGeometry
from interchange.geometry.Models.Sketch import ConstraintRef, SketchEntity


# line slots start after the entire native point table including unpublished helper points
def LinePairDrivers(
    Data: bytes,
    Start: int,
    End: int,
    Markers: Sequence[NativeMarker],
    Dimensions: tuple[NativeDimension, ...],
) -> tuple[NativeDimension, ...]:
    if not Markers or Markers[0].offset < Start + 14:
        return Dimensions
    Parallel = LineCode(Data, End, Parallel=True)
    Other = LineCode(Data, End)
    Code = Parallel if Parallel is not None else Other
    Angular = (
        AngleCode(Data, End)
        if any(Item.kind == "angle" for Item in Dimensions)
        else None
    )
    if Code is None and Angular is not None:
        Codes = {
            Value
            for Value in (
                InlineLineCode(Data, End),
                LineCode(Data, len(Data)),
                LineCode(Data, len(Data), Parallel=True),
            )
            if Value is not None
        }
        if Codes == {Angular}:
            Code = Angular
    if Code is None or (Other is not None and Other != Code):
        return Dimensions
    Base = int(Read("<i", Data, Markers[0].offset - 14)[0])
    if not 2 <= Base < len(Markers):
        return Dimensions
    Count = int(Read("<i", Data, Markers[Base].offset - 14)[0])
    if not 2 <= Count <= len(Markers) - Base:
        return Dimensions
    Lines = Markers[Base : Base + Count]
    Result: list[NativeDimension] = []
    for Item in Dimensions:
        Offset = Item.native_offset
        Supplementary = (
            Item.kind == "angle"
            and Offset is not None
            and Data[Offset + 67 : Offset + 77] == bytes.fromhex("01000100030000000000")
        )
        if (
            (
                (Item.kind == "length" and Parallel is not None)
                or (Item.kind == "angle" and Angular == Code)
            )
            and Item.native_role == "driving"
            and Item.SegmentIndices is None
            and Item.AxisClass is None
            and len(Item.operands) == 2
            and Offset is not None
            and Lines[-1].offset + 82 <= Offset <= End - 77
            and Item.native_value == Read("<d", Data, Offset)[0]
            and Data[Offset + 31 : Offset + 43]
            == (
                bytes.fromhex("020000000200000000000000")
                if Item.kind == "angle"
                else bytes.fromhex("010000000200000000000000")
            )
            and (
                Supplementary
                or Data[Offset + 67 : Offset + 77]
                == bytes.fromhex("01000100010000000000")
            )
            and all(
                Op.kind_code == Code
                and Op.offset == Offset + 43 + 12 * Index
                and Read("<HHii", Data, Op.offset) == (Code, Op.entity_index, -1, 0)
                for Index, Op in enumerate(Item.operands)
            )
        ):
            Slots = tuple(Op.entity_index for Op in Item.operands)
            Offsets = tuple(Lines[Slot].offset for Slot in Slots if 0 <= Slot < Count)
            Candidate = Replace(Item, Supplementary=Supplementary)
            if Item.kind != "angle" or (
                len(Offsets) == 2
                and CountedTurn(
                    tuple(Lines[Slot] for Slot in Slots), Markers[:Base], Candidate
                )
            ):
                Item = Replace(Candidate, LinePairOffsets=Offsets)
        Result.append(Item)
    return tuple(Result)


# a counted angle can disambiguate point slots when helper points have different prefixes
def CountedTurn(
    Lines: Sequence[NativeMarker], Points: Sequence[NativeMarker], Item: NativeDimension
) -> bool:
    if len(Lines) != 2 or Item.value_mm is None:
        return False
    Pair: list[LineGeometry] = []
    for Line in Lines:
        Handles = Line.endpoint_indices
        if (
            Handles is None
            or Line.ProjectedHandles is not None
            or any(Index < 0 or Index >= len(Points) for Index in Handles)
        ):
            return False
        Start = Points[Handles[0]].coordinates_mm
        End = Points[Handles[1]].coordinates_mm
        if Start is None or End is None or Start == End:
            return False
        Pair.append(LineGeometry(VectorTwo(*Start), VectorTwo(*End)))
    if Item.Supplementary:
        First, Second = Lines[0].endpoint_indices, Lines[1].endpoint_indices
        if (
            First is None
            or Second is None
            or (First[0] == Second[1]) == (First[1] == Second[0])
        ):
            return False
    return MatchesTurn(
        Pair[0], Pair[1], Item.native_value, Item.value_mm, Item.Supplementary
    )


# both endpoints must lie at the same signed distance from a nondegenerate parallel line
def MatchesGap(First: LineGeometry, Second: LineGeometry, Distance: float) -> bool:
    X = First.end.x - First.start.x
    Y = First.end.y - First.start.y
    U = Second.end.x - Second.start.x
    V = Second.end.y - Second.start.y
    Length = Hypot(X, Y)
    Width = Hypot(U, V)
    if not all(IsFinite(Value) and Value > 0 for Value in (Length, Width, Distance)):
        return False
    if not abs((X / Length) * (V / Width) - (Y / Length) * (U / Width)) <= 1e-10:
        return False
    Gaps = tuple(
        (X * (Point.y - First.start.y) - Y * (Point.x - First.start.x)) / Length
        for Point in (Second.start, Second.end)
    )
    return Gaps[0] * Gaps[1] > 0 and all(
        IsClose(abs(Gap), Distance, rel_tol=1e-10, abs_tol=1e-8) for Gap in Gaps
    )


# native operand order is significant even if another pair has the same measured spacing
def LinePairRefs(
    Item: NativeDimension, Rule: NativeRule, Entities: Sequence[SketchEntity]
) -> list[ConstraintRef]:
    if (
        Rule.kind != "distance"
        or Item.value_mm is None
        or Item.LinePairOffsets is None
        or len(set(Item.LinePairOffsets)) != 2
        or Rule.references
        != tuple(f"native:{Op.kind_code:04x}:{Op.entity_index}" for Op in Item.operands)
    ):
        return []
    Pair: list[SketchEntity] = []
    for Offset in Item.LinePairOffsets:
        Matches = [
            Entity
            for Entity in Entities
            if Entity.provenance is not None
            and len(Entity.provenance.spans) == 1
            and Entity.provenance.spans[0].offset == Offset
        ]
        if len(Matches) != 1:
            return []
        Pair.append(Matches[0])
    First, Second = Pair[0].geometry, Pair[1].geometry
    if (
        not isinstance(First, LineGeometry)
        or not isinstance(Second, LineGeometry)
        or not (
            MatchesTurn(
                First, Second, Item.native_value, Item.value_mm, Item.Supplementary
            )
            if Item.kind == "angle"
            else MatchesGap(First, Second, Item.value_mm)
        )
    ):
        return []
    return [ConstraintRef(Entity.id) for Entity in Pair]
