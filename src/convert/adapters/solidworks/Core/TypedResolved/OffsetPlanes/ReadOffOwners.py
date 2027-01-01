from convert.adapters.solidworks.Core.TypedResolved.NativeLink import NativeLink
from convert.adapters.solidworks.Core.TypedResolved.OffsetPlanes.CheckOffBoss import (
    CheckOffBoss,
)
from convert.adapters.solidworks.Core.TypedResolved.OffsetPlanes.CheckOffCircle import (
    CheckOffCircle,
)
from convert.adapters.solidworks.Core.TypedResolved.OffsetPlanes.CheckOffDrivers import (
    CheckOffDrivers,
)
from convert.adapters.solidworks.Core.TypedResolved.OffsetPlanes.OffsetOwner import (
    OffsetOwner,
)
from convert.adapters.solidworks.Core.TypedResolved.OffsetPlanes.ReadOffDatum import (
    ReadOffDatum,
)
from convert.adapters.solidworks.Core.TypedResolved.OffsetPlanes.ReadOffRadial import (
    ReadOffRadial,
)
from convert.adapters.solidworks.Core.TypedResolved.OffsetPlanes.ReadOffRoots import (
    ReadOffRoots,
)
from convert.adapters.solidworks.Core.TypedResolved.ReadExtrude import ReadExtrude
from convert.adapters.solidworks.Core.TypedResolved.RequireNative import RequireNative


# design and solid readers must agree on every driving owner before reconstructing a cylinder
def ReadOffOwners(LinkValue: NativeLink) -> OffsetOwner:
    Features = ReadOffRoots(LinkValue)
    Origin, Plane, Profile, BossNode = tuple(Features.values())[-4:]
    BaseValue, AxisValue, OffsetValue, Distance = ReadOffDatum(
        LinkValue, Features, Origin, Plane, Profile
    )
    BossValue = ReadExtrude(LinkValue, BossNode, Features)
    CheckOffBoss(BossValue, Profile)
    Sketch = RequireNative(Profile.FieldsValue.get("pd_f80"), "sgSketch")
    Radial = ReadOffRadial(LinkValue, Sketch)
    Radius = Radial.DepthValue.native_value
    if Radius is None:
        raise ValueError("offset circle requires a native radius")
    CheckOffCircle(LinkValue, Sketch, Radius)
    Owner = OffsetOwner(
        BaseValue, Plane, AxisValue, OffsetValue, Distance, BossValue, Radius, Radial
    )
    CheckOffDrivers(Owner, Origin)
    return Owner
