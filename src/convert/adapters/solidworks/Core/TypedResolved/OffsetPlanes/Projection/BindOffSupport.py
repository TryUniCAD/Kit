from dataclasses import replace as ReplaceValue

from convert.adapters.solidworks.Archive.Construction.OffsetPlane.OffBaseFrame import (
    OffBaseFrame,
)
from convert.adapters.solidworks.Archive.Construction.OffsetPlane.OffsetFrame import (
    OffsetFrame,
)
from convert.adapters.solidworks.Core.TypedResolved.NativeNodeId import NativeNodeId
from convert.adapters.solidworks.Core.TypedResolved.OffsetPlanes.OffsetOwner import (
    OffsetOwner,
)
from convert.adapters.solidworks.Core.TypedResolved.ReadNativeName import ReadNativeName
from interchange.Core.Common import FreezeMapping
from interchange.geometry.Models.SupportPlane import SupportPlane
from interchange.geometry.Models.Transform import Transform
from interchange.geometry.Models.VectorSpace import SpaceVector


# the volume and the public dimension must use the same signed conversion from the native metre word
def OffsetPose(Owner: OffsetOwner, Distance: float) -> Transform:
    Frame = OffsetFrame(OffBaseFrame(Owner.AxisValue), Distance)
    return Transform(
        SpaceVector(*Frame.OriginValue),
        SpaceVector(*Frame.AxisU),
        SpaceVector(*Frame.AxisV),
        SpaceVector(*Frame.NormalValue),
    )


# the generated plane references its principal datum and the sketch follows the translated carrier
def BindOffSupport(
    Values: tuple[SupportPlane, ...],
    Owner: OffsetOwner,
    DriverId: str,
    Distance: float,
) -> tuple[SupportPlane, SupportPlane]:
    PrincipalId = NativeNodeId(Owner.BaseValue)
    PlaneId = NativeNodeId(Owner.PlaneValue)
    (Parent,) = (Value for Value in Values if Value.id == f"sldprt:plane:{PrincipalId}")
    (Carrier,) = (Value for Value in Values if Value.id == f"sldprt:plane:{PlaneId}")
    if (
        len(Values) != 4
        or Parent.attributes.get("principal") is not True
        or Parent.name != ReadNativeName(Owner.BaseValue)
        or Parent.transform != OffsetPose(Owner, 0.0)
        or Carrier.attributes.get("principal") is not False
        or Carrier.name != Owner.OffsetValue.NameValue
        or Carrier.offset_parameter_id != DriverId
    ):
        raise ValueError("generated offset references disagree with the part")
    Attributes = FreezeMapping(
        {**Carrier.attributes, "native_reference_ids": (PrincipalId,)}
    )
    return Parent, ReplaceValue(
        Carrier,
        transform=OffsetPose(Owner, Distance),
        attributes=Attributes,
    )
