from convert.adapters.solidworks.Archive.Objects.ArchiveNode import ArchiveNode
from convert.adapters.solidworks.Archive.Views.RequireScalar import RequireScalar
from convert.adapters.solidworks.Core.TypedResolved.BindAnnCentre import (
    ReadCentrePoint,
    ReadCentreRule,
)
from convert.adapters.solidworks.Core.TypedResolved.NativeRecord import NativeRecord
from convert.adapters.solidworks.Core.TypedResolved.NativeRows import NativeRows
from convert.adapters.solidworks.Core.TypedResolved.Ring.RingMillimetres import (
    RingMillimetres,
)
from interchange.geometry.Models.VectorPlane import PlaneVector


# a shared fixed centre must be proved by the point identity and its own unary relation
def ReadRingCenter(SketchValue: ArchiveNode) -> tuple[int, PlaneVector]:
    Fields = SketchValue.FieldsValue
    Points = NativeRows(Fields.get("points"))
    if len(Points) != 3 or Fields.get("npoints") != 3 or Fields.get("narcs") != 2:
        raise ValueError("the ring requires one centre and two separate seam points")
    Index, Creation, _ = ReadCentrePoint(Fields, Points)
    Fixed, _, _, _ = ReadCentreRule(Fields, Index, len(Points))
    if Index != 0 or not Fixed:
        raise ValueError("the ring must fix the common centre of both circles")
    Position = NativeRecord(NativeRecord(Points[Index].get("point")).get("pos"))
    return Creation, PlaneVector(
        RingMillimetres(RequireScalar(Position.get("x"))),
        RingMillimetres(RequireScalar(Position.get("y"))),
    )
