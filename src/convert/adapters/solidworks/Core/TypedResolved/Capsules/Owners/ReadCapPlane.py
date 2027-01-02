from collections.abc import Mapping

from convert.adapters.solidworks.Archive.Construction.Part.Neutral.ReadPrincAxis import (
    ReadPrincAxis,
)
from convert.adapters.solidworks.Archive.Objects.ArchiveNode import ArchiveNode
from convert.adapters.solidworks.Assembly.PlanarMates.GraphValue import FieldInt
from convert.adapters.solidworks.Core.TypedResolved.Geometry.ReadPrismFrame import (
    ReadPrismFrame,
)
from convert.adapters.solidworks.Core.TypedResolved.NativeRecord import NativeRecord
from convert.adapters.solidworks.Core.TypedResolved.ReadNativeName import ReadNativeName
from convert.adapters.solidworks.Core.TypedResolved.RequireNative import RequireNative
from interchange.geometry.Models.Transform import Transform


# the origin and profile select the same principal datum through separate local references
def ReadCapPlane(
    Owner: ArchiveNode,
    Features: Mapping[int, ArchiveNode],
    Origin: ArchiveNode,
    Profile: ArchiveNode,
) -> tuple[ArchiveNode, Transform, str]:
    Frame = ReadPrismFrame(Profile, Owner, Features, FrontOnly=False)
    AxisValue = ReadPrincAxis(Frame)
    Reference = RequireNative(Profile.FieldsValue.get("pd_f78"), "moCompRefPlane_c")
    OriginRef = RequireNative(Origin.FieldsValue.get("pd_f78"), "moCompRefPlane_c")
    Target = NativeRecord(Reference.FieldsValue.get("ff0"))
    Plane = RequireNative(Features.get(FieldInt(Target, "f00")), "moRefPlane_c")
    if (
        (AxisValue, ReadNativeName(Plane))
        not in (("z", "Front Plane"), ("y", "Top Plane"))
        or Reference is OriginRef
        or FieldInt(Target, "f08") != 2592000
        or OriginRef.FieldsValue.get("ff0") != Target
        or ReadPrismFrame(Origin, Owner, Features, FrontOnly=False) != Frame
        or Origin.FieldsValue.get("pd_f80") is Profile.FieldsValue.get("pd_f80")
        or Profile.FieldsValue.get("f3dc") != 0
        or Profile.FieldsValue.get("pd_f110") is not None
    ):
        raise ValueError(
            "capsule requires one shared Front or Top Plane and separate local sketches"
        )
    return Plane, Frame, AxisValue
