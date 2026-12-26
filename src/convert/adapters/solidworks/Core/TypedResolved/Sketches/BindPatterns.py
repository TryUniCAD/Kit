from collections.abc import Mapping, Sequence
from dataclasses import replace as Replace
from types import MappingProxyType

from convert.adapters.solidworks.Archive.Objects.ArchiveNode import ArchiveNode
from convert.adapters.solidworks.Archive.Views.RequireScalar import RequireScalar
from convert.adapters.solidworks.Core.Native import NativeSketch
from convert.adapters.solidworks.Core.Records.NativeRule import NativeRule
from convert.adapters.solidworks.Core.TypedResolved.Lines.LineIndex import LineIndex
from convert.adapters.solidworks.Core.TypedResolved.NativeRecord import NativeRecord
from convert.adapters.solidworks.Core.TypedResolved.NativeRows import NativeRows
from convert.adapters.solidworks.Core.TypedResolved.RequireNative import RequireNative
from convert.adapters.solidworks.Core.TypedResolved.Sketches.BindOuterPoint import (
    SketchNode,
)

# sketch pattern relations share this saved dimension type
KPatternCode = 57

# the type and its two operands appear together before any pattern relation body
KPatternMark = KPatternCode.to_bytes(4, "little") + b"\x02\x00"


# an arc table slot names one marker through its own identity and endpoint slots
def ArcMarker(
    Handle: object, Sketch: NativeSketch, ArcRows: Sequence[Mapping[str, object]]
) -> int:
    Fields = RequireNative(Handle, "sgArcHandle").FieldsValue
    ArcValue = NativeRecord(ArcRows[LineIndex(Fields, "idx", "f18", 0x777F)].get("arc"))
    Matches = [
        Index
        for Index, Marker in enumerate(Sketch.markers)
        if Marker.object_index == ArcValue.get("f0c")
        and Marker.endpoint_indices == (ArcValue.get("fc8_s"), ArcValue.get("fcc_s"))
    ]
    if len(Matches) != 1:
        raise ValueError("the pattern operand names no single sketch arc")
    return Matches[0]


# each pattern keeps its saved counts and unit direction and spacing beside every relation it owns
def PatternFacts(PatternValue: Mapping[str, object]) -> dict[str, object]:
    Direction = NativeRecord(PatternValue.get("direction"))
    if PatternValue.get("count_y") != 1:
        raise ValueError("a second pattern direction has no decoded step")
    if (
        PatternValue.get("is_edge_x") != 0
        or PatternValue.get("is_edge_y") != 0
        or any(
            PatternValue.get(NameValue) is not None
            for NameValue in ("edge_x", "edge_y", "count_dimension")
        )
    ):
        raise ValueError("a pattern driven by an edge or count dimension is unproven")
    return {
        "subtype": "linear",
        "counts": (PatternValue.get("count_x"), PatternValue.get("count_y")),
        "direction": tuple(
            RequireScalar(Direction.get(AxisName)) for AxisName in ("x", "y", "z")
        ),
        "step_mm": RequireScalar(PatternValue.get("step")) * 1000,
    }


# a relation is published only when both arcs and its owning pattern resolve
def PatternRule(
    RelationValue: Mapping[str, object],
    Sketch: NativeSketch,
    Patterns: Sequence[Mapping[str, object]],
    ArcRows: Sequence[Mapping[str, object]],
) -> NativeRule:
    PatternIndex = LineIndex(RelationValue, "pattern", "pattern", 0xFFFF)
    if (
        RelationValue.get("f80") != KPatternCode
        or RelationValue.get("f90") != 2
        or PatternIndex >= len(Patterns)
    ):
        raise ValueError("the linear relation names no saved pattern")
    if RelationValue.get("scale_y") != 0 or RelationValue.get(
        "scale_x"
    ) != RelationValue.get("multiplier"):
        raise ValueError("the linear relation leaves the first pattern direction")
    SeedIndex, CopyIndex = (
        ArcMarker(RelationValue.get(NameValue), Sketch, ArcRows)
        for NameValue in ("h1", "h2")
    )
    Handle = RequireNative(RelationValue.get("h1"), "sgArcHandle")
    return NativeRule(
        id=(
            f"{Sketch.object_id}:pattern:{PatternIndex}:"
            f"{RelationValue.get('position')}"
        ),
        kind=f"native_{KPatternCode}",
        references=(f"native-index:{SeedIndex}", f"native-index:{CopyIndex}"),
        parameter=None,
        value=None,
        native_offset=Handle.StartOffset,
        native_code=KPatternCode,
        Pattern=MappingProxyType(
            {
                **PatternFacts(NativeRecord(Patterns[PatternIndex].get("pattern"))),
                "pattern": PatternIndex,
                "multiplier": RelationValue.get("multiplier"),
            }
        ),
    )


# one unresolved operand withholds every pattern relation so the inventory is never partial
def BindPatterns(Sketch: NativeSketch, Tables: Sequence[ArchiveNode]) -> NativeSketch:
    try:
        Fields = SketchNode(Tables, Sketch).FieldsValue
        Dimensions = NativeRecord(Fields.get("dims"))
        Patterns = NativeRows(Dimensions.get("linear_patterns"))
        ArcRows = NativeRows(Fields.get("arcs"))
        Rules = tuple(
            PatternRule(NativeRecord(RowValue.get("d")), Sketch, Patterns, ArcRows)
            for RowValue in NativeRows(Dimensions.get("linear_patt_cons"))
        )
    except (IndexError, TypeError, ValueError):
        return Sketch
    return Replace(Sketch, constraints=(*Sketch.constraints, *Rules))
