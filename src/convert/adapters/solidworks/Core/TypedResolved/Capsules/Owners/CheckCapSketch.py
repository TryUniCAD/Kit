from convert.adapters.solidworks.Archive.Construction.Sketch.SketchArrays import (
    KSketchArrays,
)
from convert.adapters.solidworks.Archive.Objects.ArchiveNode import ArchiveNode
from convert.adapters.solidworks.Assembly.PlanarMates.GraphValue import FieldInt
from convert.adapters.solidworks.Core.TypedResolved.Lines.IsLineState import IsLineState
from convert.adapters.solidworks.Core.TypedResolved.NativeRecord import NativeRecord
from convert.adapters.solidworks.Core.TypedResolved.NativeRows import NativeRows


# free capsule vertices cannot silently absorb another curve family or a hidden sketch constraint
def CheckCapSketch(Sketch: ArchiveNode) -> None:
    Fields = Sketch.FieldsValue
    Expected = {"points": 6, "lines": 2, "arcs": 2}
    for CountName, ArrayName in KSketchArrays:
        Count = FieldInt(Fields, CountName)
        if (
            Count != Expected.get(ArrayName, 0)
            or len(NativeRows(Fields.get(ArrayName))) != Count
        ):
            raise ValueError(
                "capsule requires six points and exactly two lines and two arcs"
            )
    Counters = NativeRecord(Fields.get("f140"))
    if (
        FieldInt(Fields, "f188") != 0
        or FieldInt(Fields, "f568") != -1
        or FieldInt(Fields, "f130") != 5
        or FieldInt(Fields, "f56c") != 5
        or FieldInt(Counters, "f08") != 7
        or FieldInt(Counters, "f0c") != 3
        or FieldInt(Counters, "f10") != 3
        or not all(
            IsLineState(Fields.get(Field))
            for Field in ("dims", "f590", "coinc", "f5d8", "f580", "f598", "f588")
        )
    ):
        raise ValueError("capsule sketch has other creation counters or relation state")
