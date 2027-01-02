from convert.adapters.solidworks.Archive.Objects.ArchiveNode import ArchiveNode
from convert.adapters.solidworks.Assembly.PlanarMates.GraphValue import FieldInt
from convert.adapters.solidworks.Core.TypedResolved.DepthOwner import DepthOwner
from convert.adapters.solidworks.Core.TypedResolved.Geometry.CheckPrismRef import (
    CheckPrismRef,
)
from convert.adapters.solidworks.Core.TypedResolved.NativeNodeId import NativeNodeId
from convert.adapters.solidworks.Core.TypedResolved.OffsetPlanes.OffsetOwner import (
    OffsetOwner,
)


# each control must remain independently editable even when two positive lengths happen to match
def CheckOffDrivers(Owner: OffsetOwner, OriginValue: ArchiveNode) -> None:
    PlaneId = NativeNodeId(Owner.PlaneValue)
    SketchId = NativeNodeId(Owner.BossValue.ProfileValue)
    BossId = NativeNodeId(Owner.BossValue.NodeValue)
    Depth = Owner.BossValue.DepthValue
    Drivers = (Owner.DistanceValue, Owner.RadialValue, Depth)
    if (
        len({Driver.Parameter for Driver in Drivers}) != len(Drivers)
        or not NativeNodeId(Owner.BaseValue) < NativeNodeId(OriginValue) == PlaneId - 2
        or SketchId != PlaneId + 1
        or BossId != SketchId + 2
    ):
        raise ValueError("offset profile has shared controls or another feature order")
    for Driver, ExpectedId in zip(
        Drivers, (PlaneId - 1, SketchId + 1, BossId + 1), strict=True
    ):
        CheckOffDrive(Driver, ExpectedId)


# a display with a second attachment or a foreign component cannot establish a local driver
def CheckOffDrive(Driver: DepthOwner, ExpectedId: int) -> None:
    Handle = Driver.HandleValue
    CheckPrismRef(Handle)
    Fields = Driver.Dimension.FieldsValue
    Parameter = Driver.Parameter.FieldsValue
    if (
        Driver.DepthValue.name != "D1"
        or Driver.DisplayValue.FieldsValue.get("n850") != 1
        or any(
            Handle.FieldsValue.get(FieldName) is not None
            for FieldName in ("f58", "fe8", "f100", "f130", "f138", "f140", "f148")
        )
        or FieldInt(Fields, "f50") != ExpectedId
        or Fields.get("f48") is not None
        or Fields.get("f60") is not None
        or any(Fields.get(NameValue) != 0 for NameValue in ("f30", "f54", "f5c", "f68"))
        or Parameter.get("f48") is not None
        or Parameter.get("f68") != 0
    ):
        raise ValueError("offset part contains a foreign or alternate dimension owner")
