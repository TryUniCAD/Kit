from dataclasses import replace as ReplaceValue

from convert.adapters.solidworks.Archive.Construction.Model.GraphValue import FieldInt
from convert.adapters.solidworks.Archive.Objects.ArchiveNode import ArchiveNode
from convert.adapters.solidworks.Core.TypedResolved.Lines.LineLoop import LineLoop
from convert.adapters.solidworks.Core.TypedResolved.Lines.ReadLineLoop import (
    ReadLineLoop,
)
from convert.adapters.solidworks.Core.TypedResolved.NativeLink import NativeLink
from convert.adapters.solidworks.Core.TypedResolved.NativeRecord import NativeRecord
from convert.adapters.solidworks.Core.TypedResolved.NativeRows import NativeRows
from convert.adapters.solidworks.Core.TypedResolved.RequireNative import RequireNative


# the ordinary loop reader can isolate geometry only after each line accounts for its sole axis constraint
def ReadJoinLoop(Linked: NativeLink, Profile: ArchiveNode) -> LineLoop:
    Sketch = RequireNative(Profile.FieldsValue.get("pd_f80"), "sgSketch")
    Fields = Sketch.FieldsValue
    Dimensions = NativeRecord(Fields.get("dims"))
    Relations = NativeRows(Dimensions.get("log_g1"))
    Lines = NativeRows(Fields.get("lines"))
    if FieldInt(Dimensions, "nlog1") != 4 or len(Relations) != 4:
        raise ValueError("joined rectangle needs four unary axis relations")
    PlainLines: list[dict[str, object]] = []
    for Index, (Entry, Relation) in enumerate(zip(Lines, Relations, strict=True)):
        Segment = NativeRecord(Entry.get("line"))
        Constraint = NativeRecord(Relation.get("d"))
        Handle = RequireNative(Constraint.get("h1"), "sgLineHandle")
        if (
            FieldInt(Segment, "f20") != 1
            or FieldInt(Constraint, "f80") != 4 + Index % 2
            or FieldInt(Handle.FieldsValue, "idx") != Index
            or FieldInt(Handle.FieldsValue, "f08") != 0
            or FieldInt(Handle.FieldsValue, "f1c") != -1
        ):
            raise ValueError("joined rectangle relation does not own its ordered line")
        PlainLines.append({**Entry, "line": {**Segment, "f20": 0}})
    Geometry = {
        **Fields,
        "lines": PlainLines,
        "dims": {**Dimensions, "nlog1": 0, "log_g1": ()},
    }
    return ReadLineLoop(ReplaceValue(Sketch, FieldsValue=Geometry), Linked)
