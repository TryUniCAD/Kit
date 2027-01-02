from convert.adapters.solidworks.Archive.Objects.ArchiveNode import ArchiveNode
from convert.adapters.solidworks.Core.TypedResolved.Curves.ReadTypedCurve import (
    ReadTypedCurve,
)
from convert.adapters.solidworks.Core.TypedResolved.LineDimensions.ReadDimRows import (
    ReadDimRows,
)
from convert.adapters.solidworks.Core.TypedResolved.NativeLink import NativeLink
from convert.adapters.solidworks.Core.TypedResolved.NativeRecord import NativeRecord
from convert.adapters.solidworks.Core.TypedResolved.NativeRows import NativeRows


# an editable cylinder requires a closed seam and a centre fixed on the translated origin
def CheckOffCircle(
    LinkValue: NativeLink, SketchValue: ArchiveNode, Radius: float
) -> None:
    Shape = ReadTypedCurve(SketchValue, LinkValue)
    Fields = SketchValue.FieldsValue
    (Entry,) = NativeRows(Fields.get("arcs"))
    Curve = NativeRecord(Entry.get("arc"))
    Groups = NativeRecord(Fields.get("dims"))
    if (
        Shape.KindValue != "circle"
        or not Shape.IsFixed
        or Shape.PointsValue != ((0.0, 0.0), (Radius, 0.0))
        or Entry.get("flags") != 0
        or Curve.get("fdc_s") != 0
        or Curve.get("fc8_s") != 1
        or Curve.get("fd0") != 1
        or Curve.get("ext") is not None
        or len(ReadDimRows(Groups, "nlog1", "log_g1")) != 1
        or any(
            Groups.get(GroupName)
            for GroupName in ("val_g2", "val_g3", "log_g2", "log_g3", "offset_dims")
        )
    ):
        raise ValueError("offset radius disagrees with the fixed centre or circle seam")
