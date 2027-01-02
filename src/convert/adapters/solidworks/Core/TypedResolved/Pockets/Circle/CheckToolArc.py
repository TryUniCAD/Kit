from convert.adapters.solidworks.Archive.Construction.Sketch.SketchArrays import (
    KSketchArrays,
)
from convert.adapters.solidworks.Archive.Objects.ArchiveNode import ArchiveNode
from convert.adapters.solidworks.Assembly.PlanarMates.GraphValue import FieldInt
from convert.adapters.solidworks.Core.TypedResolved.LineDimensions.ReadDimHandle import (
    ReadDimHandle,
)
from convert.adapters.solidworks.Core.TypedResolved.LineDimensions.ReadDimRows import (
    ReadDimRows,
)
from convert.adapters.solidworks.Core.TypedResolved.Lines.CheckLineEntity import (
    CheckLineEntity,
)
from convert.adapters.solidworks.Core.TypedResolved.Lines.IsLineState import IsLineState
from convert.adapters.solidworks.Core.TypedResolved.NativeRecord import NativeRecord
from convert.adapters.solidworks.Core.TypedResolved.NativeRows import NativeRows


# the marker precedes the centre in creation order but occupies the second point slot at both arc ends
def CheckToolArc(Sketch: ArchiveNode, Driven: bool) -> None:
    Fields = Sketch.FieldsValue
    Expected = {"points": 2, "arcs": 1}
    for CountName, ArrayName in KSketchArrays:
        if len(ReadDimRows(Fields, CountName, ArrayName)) != Expected.get(ArrayName, 0):
            raise ValueError(
                "pocket sketch requires two points and a single full circle"
            )
    Counters = NativeRecord(Fields.get("f140"))
    if (
        FieldInt(Fields, "f188") != 0
        or FieldInt(Fields, "f568") != -1
        or FieldInt(Fields, "f130") != 2
        or FieldInt(Fields, "f56c") != 2
        or FieldInt(Counters, "f08") != 3
        or FieldInt(Counters, "f0c") != 1
        or FieldInt(Counters, "f10") != 2
        or not all(
            IsLineState(Fields.get(Field))
            for Field in ("f590", "coinc", "f5d8", "f580", "f598", "f588")
        )
    ):
        raise ValueError("pocket sketch has other creation counters or relation state")
    (Entry,) = NativeRows(Fields.get("arcs"))
    Curve = NativeRecord(Entry.get("arc"))
    CheckLineEntity(Curve, References=int(Driven))
    if (
        FieldInt(Entry, "flags") != 0
        or FieldInt(Curve, "fdc_s") != 0
        or FieldInt(Curve, "fd4") != 0
        or any(
            FieldInt(Curve, Field) != 1
            for Field in ("f08", "f0c", "fc8_s", "fcc_s", "fd0", "fd8")
        )
        or any(FieldInt(Curve, Field) != -2 for Field in ("fe0", "fe4", "fe8", "fec"))
        or Curve.get("seg_tol") != -1.0
    ):
        raise ValueError("pocket arc has another centre, seam or direction")
    for Index, Record in enumerate(NativeRows(Fields.get("points"))):
        Point = NativeRecord(Record.get("point"))
        IsCenter = Index == 0
        CheckLineEntity(Point, References=int(Driven and IsCenter))
        if (
            FieldInt(Record, "kind") != 0
            or FieldInt(Point, "f08") != 0
            or FieldInt(Point, "f0c") != (2 if IsCenter else 1)
            or FieldInt(Point, "pflags") != 30
            or FieldInt(Point, "fe4") != (0 if IsCenter else 2)
            or FieldInt(Point, "fe8") != (1 if IsCenter else 2)
            or FieldInt(Point, "fec") != int(IsCenter)
            or FieldInt(Point, "has_jet") != 0
            or FieldInt(Point, "ff0") != 0
            or FieldInt(Point, "f108") != -2
            or Point.get("h2") is not None
            or (IsCenter and Point.get("h1") is not None)
            or (not IsCenter and ReadDimHandle(Point.get("h1"), "sgArcHandle") != 0)
        ):
            raise ValueError("pocket point has another role or incident handle")
