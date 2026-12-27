from collections.abc import Mapping, Sequence
from dataclasses import replace as Replace

from convert.adapters.solidworks.Archive.Objects.ArchiveNode import ArchiveNode
from convert.adapters.solidworks.Archive.Objects.RuntimeClass import RuntimeClass
from convert.adapters.solidworks.Core.Native import NativeSketch
from convert.adapters.solidworks.Core.NativeMarker import NativeMarker
from convert.adapters.solidworks.Core.Records.SketchPattern import SketchPattern
from convert.adapters.solidworks.Core.TypedResolved.NativeRecord import NativeRecord
from convert.adapters.solidworks.Core.TypedResolved.NativeRows import NativeRows
from convert.adapters.solidworks.Core.TypedResolved.Sketches.BindShapes import (
    ReadCurves,
)

# each saved table lists relations between this many entity handles
KRelationTables = (
    ("log_g1", ("h1",)),
    ("log_g2", ("h1", "h2")),
    ("log_g3", ("h1", "h2", "h3")),
    ("circular_patt_cons", ("h1", "h2")),
)

# rows in these tables are relations whose operands this binding cannot name
KOpenTables = (
    "offset_dims",
    "iso",
    "linear_patterns",
    "linear_patt_cons",
    "list_7c0",
    "list_9f0",
    "groups",
)

# a handle class names the table that its index points into
KHandleTables = {
    "sgPointHandle": "points",
    "sgLineHandle": "lines",
    "sgArcHandle": "arcs",
}


# only repeated circles can be mistaken for a pattern or hide one
def HasRepeats(Sketch: NativeSketch) -> bool:
    return (
        sum(
            Marker.endpoint_indices is not None
            and Marker.endpoint_indices[0] == Marker.endpoint_indices[1]
            for Marker in Sketch.markers
        )
        > 1
    )


# markers follow the point line and arc tables so a table index gives one marker
def ReadHandle(
    HandleValue: object, Fields: Mapping[str, object], Markers: Sequence[NativeMarker]
) -> int:
    if (
        not isinstance(HandleValue, ArchiveNode)
        or not isinstance(HandleValue.ClassValue, RuntimeClass)
        or HandleValue.ClassValue.NameValue not in KHandleTables
    ):
        raise ValueError("a sketch relation names an unsupported entity")
    TableName = KHandleTables[HandleValue.ClassValue.NameValue]
    RowIndex = HandleValue.FieldsValue.get("idx")
    if not isinstance(RowIndex, int) or not 0 <= RowIndex < len(
        NativeRows(Fields.get(TableName))
    ):
        raise ValueError("a sketch relation points outside its entity table")
    for Earlier in KHandleTables.values():
        if Earlier == TableName:
            break
        RowIndex += len(NativeRows(Fields.get(Earlier)))
    if RowIndex >= len(Markers):
        raise ValueError("a sketch relation points outside the sketch markers")
    return RowIndex


# the count parameter and centre handle define a saved circular pattern
def ReadPattern(
    PatternValue: Mapping[str, object],
    Fields: Mapping[str, object],
    Markers: Sequence[NativeMarker],
) -> SketchPattern:
    CountNode = PatternValue.get("cnt_dim")
    if (
        not isinstance(CountNode, ArchiveNode)
        or PatternValue.get("had_centre_point") != 1
    ):
        raise ValueError("a circular pattern lacks its count or centre point")
    Parameter = CountNode.FieldsValue.get("f28")
    RelationType = CountNode.FieldsValue.get("f80")
    CountValue = (
        Parameter.FieldsValue.get("f58") if isinstance(Parameter, ArchiveNode) else None
    )
    if not isinstance(CountValue, int) or not isinstance(RelationType, int):
        raise ValueError("a circular pattern count is not an integer")
    return SketchPattern(
        RelationType,
        CountValue,
        ReadHandle(PatternValue.get("centre_point"), Fields, Markers),
    )


# value relations are published as dimensions and every other relation must be named here
def BindRelations(Sketch: NativeSketch, Fields: Mapping[str, object]) -> NativeSketch:
    _ = ReadCurves(Sketch, Fields, len(NativeRows(Fields.get("points"))))
    Tables = NativeRecord(Fields.get("dims"))
    if any(Tables.get(TableName) for TableName in KOpenTables):
        raise ValueError("the sketch holds a relation without decoded operands")
    Relations: list[tuple[int, tuple[int, ...]]] = []
    for TableName, HandleNames in KRelationTables:
        for RowValue in NativeRows(Tables.get(TableName)):
            Relation = NativeRecord(RowValue.get("d"))
            RelationType = Relation.get("f80")
            if not isinstance(RelationType, int):
                raise ValueError("a sketch relation lacks its type")
            Relations.append(
                (
                    RelationType,
                    tuple(
                        ReadHandle(Relation.get(NameValue), Fields, Sketch.markers)
                        for NameValue in HandleNames
                    ),
                )
            )
    return Replace(
        Sketch,
        Relations=tuple(Relations),
        CircularPatterns=tuple(
            ReadPattern(NativeRecord(RowValue.get("d")), Fields, Sketch.markers)
            for RowValue in NativeRows(Tables.get("circular_patterns"))
        ),
    )
