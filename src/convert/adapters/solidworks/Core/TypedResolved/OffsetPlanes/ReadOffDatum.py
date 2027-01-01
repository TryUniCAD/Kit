from collections.abc import Mapping

from convert.adapters.solidworks.Archive.Construction.OffsetPlane.MakeOffsetData import (
    MakeOffsetData,
)
from convert.adapters.solidworks.Archive.Construction.OffsetPlane.OffBaseFrame import (
    OffBaseFrame,
)
from convert.adapters.solidworks.Archive.Construction.OffsetPlane.OffsetFrame import (
    OffsetFrame,
)
from convert.adapters.solidworks.Archive.Construction.OffsetPlane.OffsetInput import (
    OffsetInput,
)
from convert.adapters.solidworks.Archive.Objects.ArchiveNode import ArchiveNode
from convert.adapters.solidworks.Assembly.PlanarMates.GraphValue import FieldInt
from convert.adapters.solidworks.Core.TypedResolved.DepthOwner import DepthOwner
from convert.adapters.solidworks.Core.TypedResolved.NativeLink import NativeLink
from convert.adapters.solidworks.Core.TypedResolved.NativeRecord import NativeRecord
from convert.adapters.solidworks.Core.TypedResolved.OffsetPlanes.CheckOffLink import (
    CheckOffLink,
)
from convert.adapters.solidworks.Core.TypedResolved.OffsetPlanes.ReadOffBase import (
    ReadOffBase,
)
from convert.adapters.solidworks.Core.TypedResolved.ReadDepthOwner import ReadDepthOwner
from convert.adapters.solidworks.Core.TypedResolved.ReadNativeName import ReadNativeName
from convert.adapters.solidworks.Core.TypedResolved.ReadParents import ReadParents
from convert.adapters.solidworks.Core.TypedResolved.RequireNative import RequireNative


# the sign moves the datum along its parent normal without reversing the supported extrusion
def ReadOffDatum(
    LinkValue: NativeLink,
    Features: Mapping[int, ArchiveNode],
    OriginValue: ArchiveNode,
    PlaneValue: ArchiveNode,
    ProfileValue: ArchiveNode,
) -> tuple[ArchiveNode, str, OffsetInput, DepthOwner]:
    RootValue = LinkValue.ConfigValue.RootValue
    Fields = PlaneValue.FieldsValue
    Geometry = RequireNative(Fields.get("f6f8"), "moFaceRefPlnData_c")
    DataFields = Geometry.FieldsValue
    Reverse = FieldInt(DataFields, "fa0")
    if (
        Reverse not in (0, 1)
        or Fields.get("f6dc") != 4
        or Fields.get("f6e8") is not None
        or any(Fields.get(NameValue) != 0 for NameValue in ("f35c", "f6e0", "f6f0"))
        or Fields.get("f6c0") != dict.fromkeys(("x", "y", "z"), 0.0)
        or ReadParents(PlaneValue)
        or ReadParents(ProfileValue)
    ):
        raise ValueError("offset datum has an alternate reference or construction mode")
    Wrapper = NativeRecord(DataFields.get("f90"))
    BaseValue, AxisValue = ReadOffBase(Wrapper, RootValue, OriginValue, Features)
    Display = RequireNative(DataFields.get("f98"), "moDisplayDistanceDim_c")
    Driver = ReadDepthOwner(LinkValue, Display, OwnerSlot="f6f8.f98")
    Distance = Driver.DepthValue.native_value
    if Distance is None:
        raise ValueError("offset datum has no driving distance")
    Intent = OffsetInput(ReadNativeName(PlaneValue), Distance, bool(Reverse), 19000)
    Frame = OffsetFrame(OffBaseFrame(AxisValue), -Distance if Reverse else Distance)
    Expected = MakeOffsetData(Frame, dict(Wrapper), Intent.IsReversed)
    CheckOffLink(ProfileValue.FieldsValue.get("pd_f78"), RootValue, PlaneValue, 0)
    if DataFields != {
        **Expected.FieldsValue,
        "f98": Display,
    } or ProfileValue.FieldsValue.get("pd_ff0") != DataFields.get("f20"):
        raise ValueError("offset distance disagrees with the datum or sketch frame")
    return BaseValue, AxisValue, Intent, Driver
