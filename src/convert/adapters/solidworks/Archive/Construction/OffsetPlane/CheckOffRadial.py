from convert.adapters.solidworks.Archive.Construction.Circles.NeedCircle import (
    NeedCircle,
)
from convert.adapters.solidworks.Archive.Construction.Geometry.FrameXform import (
    FrameXform,
)
from convert.adapters.solidworks.Archive.Construction.OffsetPlane.MakeOffsetSup import (
    MakeOffsetSup,
)
from convert.adapters.solidworks.Archive.Construction.OffsetPlane.OffsetGraph import (
    OffsetGraph,
)
from convert.adapters.solidworks.Archive.Construction.Profile.ProfileGraph import (
    ProfileGraph,
)
from convert.adapters.solidworks.Archive.Objects.ArchiveNode import ArchiveNode
from convert.adapters.solidworks.Archive.Views.RequireScalar import RequireScalar
from convert.adapters.solidworks.Assembly.PlanarMates.GraphValue import RequireRecord


# a translated radial view is valid only through the actual offset datum and its local centre
def CheckOffRadial(
    GraphValue: ProfileGraph, OffsetValue: OffsetGraph, IsDiameter: bool
) -> None:
    Profile = GraphValue.ProfileValue
    OwnerValue = ArchiveNode.RequireNode(Profile.FieldsValue.get("owner"))
    Support = MakeOffsetSup(OwnerValue, OffsetValue)
    Actual = GraphValue.ReferenceValue
    Component = ArchiveNode.RequireNode(Actual.FieldsValue.get("f58"))
    Expected = ArchiveNode.RequireNode(Support.FieldsValue["f58"])
    Geometry = NeedCircle(GraphValue)
    Point = RequireRecord(Geometry.CenterValue.FieldsValue.get("pos"))
    if (
        IsDiameter
        or RequireScalar(Point["x"]) != 0.0
        or RequireScalar(Point["y"]) != 0.0
        or Profile.FieldsValue.get("pd_f80") is not Geometry.SketchValue
        or Geometry.SketchValue.FieldsValue.get("f138") is not Profile
    ):
        raise ValueError("radial view requires the actual centred offset sketch")
    if (
        GraphValue.FrameValue != OffsetValue.FrameValue
        or Profile.FieldsValue.get("pd_ff0") != FrameXform(OffsetValue.FrameValue)
        or Profile.FieldsValue.get("pd_f78") is not Actual
        or Actual.ClassValue != Support.ClassValue
        or Component.ClassValue != Expected.ClassValue
        or Component.FieldsValue != Expected.FieldsValue
        or Actual.FieldsValue != {**Support.FieldsValue, "f58": Component}
    ):
        raise ValueError("offset profile requires its actual linked datum frame")
