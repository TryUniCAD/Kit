from convert.adapters.solidworks.Archive.Objects.ArchiveNode import ArchiveNode
from convert.adapters.solidworks.Assembly.PlanarMates.GraphValue import FieldInt
from convert.adapters.solidworks.Core.TypedResolved.Lines.CheckLineEntity import (
    CheckLineEntity,
)
from convert.adapters.solidworks.Core.TypedResolved.NativeRecord import NativeRecord
from convert.adapters.solidworks.Core.TypedResolved.NativeRows import NativeRows


# permanence follows array insertion while the closed contour alternates between line and arc indices
def CheckCapEdges(Sketch: ArchiveNode) -> None:
    Fields = Sketch.FieldsValue
    for KindName, Parity in (("line", 0), ("arc", 1)):
        for Index, Entry in enumerate(NativeRows(Fields.get(KindName + "s"))):
            Segment = NativeRecord(Entry.get(KindName))
            CheckLineEntity(Segment)
            Start = Index * 2 + Parity
            if (
                FieldInt(Entry, "flags") != 0
                or FieldInt(Segment, "f08") != Parity * 2 + Index + 1
                or FieldInt(Segment, "f0c") != Index + 1
                or FieldInt(Segment, "fc8_s") != Start
                or FieldInt(Segment, "fcc_s") != (Start + 1) % 4
                or FieldInt(Segment, "fd0") != 1
                or FieldInt(Segment, "fd4") != 0
                or Segment.get("seg_tol") != -1.0
            ):
                raise ValueError("capsule segment disagrees with its ordered boundary")
            if KindName == "line":
                if FieldInt(Segment, "fe8") != 0:
                    raise ValueError("capsule requires ordinary local lines")
            elif (
                FieldInt(Segment, "fdc_s") != 5 - Index
                or FieldInt(Segment, "fd8") != 1
                or any(
                    FieldInt(Segment, Field) != -2
                    for Field in ("fe0", "fe4", "fe8", "fec")
                )
            ):
                raise ValueError("capsule arc has another centre or direction")
