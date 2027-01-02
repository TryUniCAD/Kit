from convert.adapters.solidworks.Archive.Objects.ArchiveNode import ArchiveNode
from convert.adapters.solidworks.Archive.Views.RequireScalar import RequireScalar
from convert.adapters.solidworks.Core.TypedResolved.NativeRecord import NativeRecord
from convert.adapters.solidworks.Core.TypedResolved.NativeRows import NativeRows
from convert.adapters.solidworks.Core.TypedResolved.RequireNative import RequireNative
from interchange.Enums.EnumGeometry import GeometryKind
from interchange.geometry.Models.GeometryCurves import CircleGeometry
from interchange.geometry.Models.Sketch import SketchEntity
from interchange.geometry.Models.VectorPlane import PlaneVector


# the radius owns the exact metre value because subtracting a translated seam can lose precision
def ReadRingMember(
    SketchValue: ArchiveNode, Center: PlaneVector, Index: int, Length: float
) -> SketchEntity:
    Fields = SketchValue.FieldsValue
    Entry = NativeRows(Fields.get("arcs"))[Index]
    Curve = NativeRecord(Entry.get("arc"))
    Member = Index + 1
    Marker = NativeRecord(NativeRows(Fields.get("points"))[Member].get("point"))
    Handle = RequireNative(Marker.get("h1"), "sgArcHandle")
    Position = NativeRecord(Marker.get("pos"))
    if (
        Entry.get("flags") != 0
        or Curve.get("f08") != Member
        or Curve.get("fc8_s") != Member
        or Curve.get("fcc_s") != Member
        or Curve.get("fd8") != 1
        or Curve.get("fd0") != 1
        or Curve.get("ext") is not None
        or Handle.FieldsValue.get("idx") != Index
        or RequireScalar(Position.get("x")) != Center.x * 0.001 + Length
        or RequireScalar(Position.get("y")) != Center.y * 0.001
    ):
        raise ValueError("the ring radius does not match its closing arc and seam")
    return SketchEntity(
        f"arc:{Member}",
        GeometryKind.KCircle,
        CircleGeometry(Center, Length * 1000),
        attributes={"object_index": Member},
    )
